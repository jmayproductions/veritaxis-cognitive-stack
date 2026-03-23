"""
Neural Puppet Template Creator
Interactive tool for creating layered puppet templates from character images.

This module provides a GUI interface for users to segment character images
into layers and define joint connections for the Neural Puppet system.
"""

import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
from PIL import Image, ImageTk
import json
import os
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from scipy.spatial import Delaunay

from scripts.ai.neural_puppet.neural_puppet_core import LayeredMesh, MeshLayer, JointConnection, create_puppet_template_from_segmentation


@dataclass
class LayerInfo:
    """Information about a puppet layer"""
    name: str
    color: Tuple[int, int, int]
    z_order: int
    mask: Optional[np.ndarray] = None
    visible: bool = True


class PuppetTemplateCreator:
    """Interactive GUI for creating puppet templates"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Neural Puppet Template Creator")
        self.root.geometry("1200x800")
        
        # Image data
        self.original_image = None
        self.display_image = None
        self.image_scale = 1.0
        
        # Layer data
        self.layers: Dict[str, LayerInfo] = {}
        self.current_layer = None
        self.layer_colors = [
            (255, 0, 0),    # Red
            (0, 255, 0),    # Green
            (0, 0, 255),    # Blue
            (255, 255, 0),  # Yellow
            (255, 0, 255),  # Magenta
            (0, 255, 255),  # Cyan
            (255, 128, 0),  # Orange
            (128, 0, 255),  # Purple
        ]
        self.next_color_index = 0
        
        # Drawing state
        self.drawing = False
        self.brush_size = 10
        self.eraser_mode = False
        
        # Joint connections
        self.joints: List[Tuple[str, str, float, float]] = []  # layer1, layer2, x, y
        self.joint_mode = False
        self.selected_joint_layer = None
        
        # UI setup
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel for controls
        left_panel = ttk.Frame(main_frame, width=300)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
        left_panel.pack_propagate(False)
        
        # Right panel for image
        right_panel = ttk.Frame(main_frame)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.setup_controls(left_panel)
        self.setup_canvas(right_panel)
        
    def setup_controls(self, parent):
        """Setup control panel"""
        # File operations
        file_frame = ttk.LabelFrame(parent, text="File Operations")
        file_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(file_frame, text="Load Image", command=self.load_image).pack(fill=tk.X, pady=2)
        ttk.Button(file_frame, text="Save Template", command=self.save_template).pack(fill=tk.X, pady=2)
        ttk.Button(file_frame, text="Load Template", command=self.load_template).pack(fill=tk.X, pady=2)
        
        # Layer management
        layer_frame = ttk.LabelFrame(parent, text="Layers")
        layer_frame.pack(fill=tk.X, pady=(0, 5))
        
        # Add layer controls
        add_frame = ttk.Frame(layer_frame)
        add_frame.pack(fill=tk.X, pady=2)
        
        self.layer_name_var = tk.StringVar(value="new_layer")
        ttk.Label(add_frame, text="Name:").pack(side=tk.LEFT)
        ttk.Entry(add_frame, textvariable=self.layer_name_var, width=15).pack(side=tk.LEFT, padx=(5, 0))
        ttk.Button(add_frame, text="Add", command=self.add_layer).pack(side=tk.RIGHT)
        
        # Layer list
        self.layer_listbox = tk.Listbox(layer_frame, height=8)
        self.layer_listbox.pack(fill=tk.X, pady=2)
        self.layer_listbox.bind('<<ListboxSelect>>', self.on_layer_select)
        
        # Layer controls
        layer_controls = ttk.Frame(layer_frame)
        layer_controls.pack(fill=tk.X, pady=2)
        
        ttk.Button(layer_controls, text="Delete", command=self.delete_layer).pack(side=tk.LEFT)
        ttk.Button(layer_controls, text="Color", command=self.change_layer_color).pack(side=tk.LEFT, padx=(5, 0))
        
        # Z-order controls
        z_frame = ttk.Frame(layer_frame)
        z_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(z_frame, text="Z-Order:").pack(side=tk.LEFT)
        self.z_order_var = tk.IntVar(value=0)
        ttk.Spinbox(z_frame, from_=0, to=10, textvariable=self.z_order_var, 
                   width=5, command=self.update_layer_z_order).pack(side=tk.LEFT, padx=(5, 0))
        
        # Drawing tools
        draw_frame = ttk.LabelFrame(parent, text="Drawing Tools")
        draw_frame.pack(fill=tk.X, pady=(0, 5))
        
        # Tool selection
        self.tool_var = tk.StringVar(value="brush")
        ttk.Radiobutton(draw_frame, text="Brush", variable=self.tool_var, 
                       value="brush", command=self.select_tool).pack(anchor=tk.W)
        ttk.Radiobutton(draw_frame, text="Eraser", variable=self.tool_var, 
                       value="eraser", command=self.select_tool).pack(anchor=tk.W)
        
        # Brush size
        brush_frame = ttk.Frame(draw_frame)
        brush_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(brush_frame, text="Size:").pack(side=tk.LEFT)
        self.brush_size_var = tk.IntVar(value=10)
        brush_scale = ttk.Scale(brush_frame, from_=1, to=50, variable=self.brush_size_var,
                               orient=tk.HORIZONTAL, command=self.update_brush_size)
        brush_scale.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))
        
        # Clear layer
        ttk.Button(draw_frame, text="Clear Layer", command=self.clear_current_layer).pack(fill=tk.X, pady=2)
        
        # Joint connections
        joint_frame = ttk.LabelFrame(parent, text="Joint Connections")
        joint_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.joint_mode_var = tk.BooleanVar()
        ttk.Checkbutton(joint_frame, text="Joint Mode", variable=self.joint_mode_var,
                       command=self.toggle_joint_mode).pack(anchor=tk.W)
        
        # Joint list
        self.joint_listbox = tk.Listbox(joint_frame, height=5)
        self.joint_listbox.pack(fill=tk.X, pady=2)
        
        ttk.Button(joint_frame, text="Delete Joint", command=self.delete_joint).pack(fill=tk.X, pady=2)
        
        # Export
        export_frame = ttk.LabelFrame(parent, text="Export")
        export_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(export_frame, text="Create Puppet Mesh", command=self.create_puppet_mesh).pack(fill=tk.X, pady=2)
        ttk.Button(export_frame, text="Preview Mesh", command=self.preview_mesh).pack(fill=tk.X, pady=2)
        
    def setup_canvas(self, parent):
        """Setup image canvas"""
        canvas_frame = ttk.Frame(parent)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas with scrollbars
        self.canvas = tk.Canvas(canvas_frame, bg='white')
        
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        
        self.canvas.configure(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)
        
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Bind mouse events
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        
    def load_image(self):
        """Load a reference image"""
        file_path = filedialog.askopenfilename(
            title="Select Reference Image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff")]
        )
        
        if file_path:
            try:
                # Load image
                self.original_image = cv2.imread(file_path)
                self.original_image = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2RGB)
                
                # Calculate scale to fit canvas
                canvas_width = self.canvas.winfo_width()
                canvas_height = self.canvas.winfo_height()
                
                if canvas_width > 1 and canvas_height > 1:  # Canvas is initialized
                    img_h, img_w = self.original_image.shape[:2]
                    scale_w = canvas_width / img_w
                    scale_h = canvas_height / img_h
                    self.image_scale = min(scale_w, scale_h, 1.0)  # Don't scale up
                else:
                    self.image_scale = 1.0
                    
                self.update_display()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {e}")
                
    def update_display(self):
        """Update the canvas display"""
        if self.original_image is None:
            return
            
        # Create display image
        img_h, img_w = self.original_image.shape[:2]
        display_w = int(img_w * self.image_scale)
        display_h = int(img_h * self.image_scale)
        
        display_img = cv2.resize(self.original_image, (display_w, display_h))
        
        # Overlay layer masks
        overlay = display_img.copy()
        for layer_name, layer_info in self.layers.items():
            if layer_info.visible and layer_info.mask is not None:
                # Resize mask to display size
                mask_resized = cv2.resize(layer_info.mask, (display_w, display_h))
                
                # Create colored overlay
                color_overlay = np.zeros_like(overlay)
                color_overlay[mask_resized > 0] = layer_info.color
                
                # Blend with main image
                alpha = 0.3
                overlay = cv2.addWeighted(overlay, 1 - alpha, color_overlay, alpha, 0)
                
        self.display_image = overlay
        
        # Convert to PhotoImage
        pil_image = Image.fromarray(self.display_image)
        self.photo_image = ImageTk.PhotoImage(pil_image)
        
        # Update canvas
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo_image)
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
        # Draw joints
        self.draw_joints()
        
    def draw_joints(self):
        """Draw joint connections on canvas"""
        for layer1, layer2, x, y in self.joints:
            # Convert normalized coordinates to canvas coordinates
            if self.original_image is not None:
                img_h, img_w = self.original_image.shape[:2]
                canvas_x = x * img_w * self.image_scale
                canvas_y = y * img_h * self.image_scale
                
                # Draw joint marker
                self.canvas.create_oval(
                    canvas_x - 5, canvas_y - 5, canvas_x + 5, canvas_y + 5,
                    fill="red", outline="black", width=2
                )
                
                # Draw label
                self.canvas.create_text(
                    canvas_x, canvas_y - 15,
                    text=f"{layer1}-{layer2}",
                    fill="red", font=("Arial", 8)
                )
                
    def add_layer(self):
        """Add a new layer"""
        layer_name = self.layer_name_var.get().strip()
        
        if not layer_name:
            messagebox.showerror("Error", "Layer name cannot be empty")
            return
            
        if layer_name in self.layers:
            messagebox.showerror("Error", "Layer name already exists")
            return
            
        # Get next color
        color = self.layer_colors[self.next_color_index % len(self.layer_colors)]
        self.next_color_index += 1
        
        # Create layer
        layer_info = LayerInfo(
            name=layer_name,
            color=color,
            z_order=len(self.layers),
            mask=None if self.original_image is None else np.zeros(self.original_image.shape[:2], dtype=np.uint8)
        )
        
        self.layers[layer_name] = layer_info
        
        # Update UI
        self.update_layer_list()
        self.layer_listbox.selection_set(len(self.layers) - 1)
        self.on_layer_select(None)
        
        # Clear name field
        self.layer_name_var.set("new_layer")
        
    def update_layer_list(self):
        """Update the layer list display"""
        self.layer_listbox.delete(0, tk.END)
        
        # Sort layers by z-order
        sorted_layers = sorted(self.layers.items(), key=lambda x: x[1].z_order)
        
        for layer_name, layer_info in sorted_layers:
            color_hex = f"#{layer_info.color[0]:02x}{layer_info.color[1]:02x}{layer_info.color[2]:02x}"
            display_text = f"{layer_info.z_order}: {layer_name}"
            self.layer_listbox.insert(tk.END, display_text)
            
    def on_layer_select(self, event):
        """Handle layer selection"""
        selection = self.layer_listbox.curselection()
        if selection:
            # Get layer name from selection
            selected_text = self.layer_listbox.get(selection[0])
            layer_name = selected_text.split(": ", 1)[1]
            
            self.current_layer = layer_name
            layer_info = self.layers[layer_name]
            
            # Update z-order spinbox
            self.z_order_var.set(layer_info.z_order)
            
    def delete_layer(self):
        """Delete the selected layer"""
        if self.current_layer and self.current_layer in self.layers:
            del self.layers[self.current_layer]
            self.current_layer = None
            self.update_layer_list()
            self.update_display()
            
    def change_layer_color(self):
        """Change the color of the selected layer"""
        if self.current_layer and self.current_layer in self.layers:
            layer_info = self.layers[self.current_layer]
            
            color = colorchooser.askcolor(
                initialcolor=layer_info.color,
                title="Choose Layer Color"
            )
            
            if color[0]:  # User didn't cancel
                layer_info.color = tuple(int(c) for c in color[0])
                self.update_display()
                
    def update_layer_z_order(self):
        """Update the z-order of the selected layer"""
        if self.current_layer and self.current_layer in self.layers:
            new_z_order = self.z_order_var.get()
            self.layers[self.current_layer].z_order = new_z_order
            self.update_layer_list()
            
    def select_tool(self):
        """Select drawing tool"""
        self.eraser_mode = (self.tool_var.get() == "eraser")
        
    def update_brush_size(self, value):
        """Update brush size"""
        self.brush_size = int(float(value))
        
    def clear_current_layer(self):
        """Clear the current layer"""
        if self.current_layer and self.current_layer in self.layers:
            layer_info = self.layers[self.current_layer]
            if layer_info.mask is not None:
                layer_info.mask.fill(0)
                self.update_display()
                
    def toggle_joint_mode(self):
        """Toggle joint creation mode"""
        self.joint_mode = self.joint_mode_var.get()
        
    def on_canvas_click(self, event):
        """Handle canvas click"""
        if self.original_image is None:
            return
            
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        
        if self.joint_mode:
            self.handle_joint_click(canvas_x, canvas_y)
        else:
            self.handle_draw_start(canvas_x, canvas_y)
            
    def on_canvas_drag(self, event):
        """Handle canvas drag"""
        if self.drawing and not self.joint_mode:
            canvas_x = self.canvas.canvasx(event.x)
            canvas_y = self.canvas.canvasy(event.y)
            self.handle_draw_continue(canvas_x, canvas_y)
            
    def on_canvas_release(self, event):
        """Handle canvas release"""
        self.drawing = False
        
    def handle_joint_click(self, canvas_x, canvas_y):
        """Handle joint creation click"""
        if not self.current_layer or self.current_layer not in self.layers:
            messagebox.showwarning("Warning", "Please select a layer first")
            return
            
        # Convert canvas coordinates to normalized coordinates
        img_h, img_w = self.original_image.shape[:2]
        norm_x = canvas_x / (img_w * self.image_scale)
        norm_y = canvas_y / (img_h * self.image_scale)
        
        # Clamp to [0, 1]
        norm_x = max(0, min(1, norm_x))
        norm_y = max(0, min(1, norm_y))
        
        if self.selected_joint_layer is None:
            # First layer selection
            self.selected_joint_layer = self.current_layer
            messagebox.showinfo("Info", f"Selected layer '{self.current_layer}'. Click on another layer to create joint.")
        else:
            # Second layer selection - create joint
            if self.selected_joint_layer != self.current_layer:
                joint = (self.selected_joint_layer, self.current_layer, norm_x, norm_y)
                self.joints.append(joint)
                
                # Update joint list
                self.joint_listbox.insert(tk.END, f"{self.selected_joint_layer} <-> {self.current_layer}")
                
                self.update_display()
                
            self.selected_joint_layer = None
            
    def delete_joint(self):
        """Delete selected joint"""
        selection = self.joint_listbox.curselection()
        if selection:
            joint_index = selection[0]
            del self.joints[joint_index]
            self.joint_listbox.delete(joint_index)
            self.update_display()
            
    def handle_draw_start(self, canvas_x, canvas_y):
        """Start drawing on the current layer"""
        if not self.current_layer or self.current_layer not in self.layers:
            return
            
        self.drawing = True
        self.draw_on_mask(canvas_x, canvas_y)
        
    def handle_draw_continue(self, canvas_x, canvas_y):
        """Continue drawing on the current layer"""
        if self.drawing:
            self.draw_on_mask(canvas_x, canvas_y)
            
    def draw_on_mask(self, canvas_x, canvas_y):
        """Draw on the current layer mask"""
        if not self.current_layer or self.current_layer not in self.layers:
            return
            
        layer_info = self.layers[self.current_layer]
        if layer_info.mask is None:
            return
            
        # Convert canvas coordinates to image coordinates
        img_h, img_w = self.original_image.shape[:2]
        img_x = int(canvas_x / self.image_scale)
        img_y = int(canvas_y / self.image_scale)
        
        # Clamp coordinates
        img_x = max(0, min(img_w - 1, img_x))
        img_y = max(0, min(img_h - 1, img_y))
        
        # Draw on mask
        value = 0 if self.eraser_mode else 255
        cv2.circle(layer_info.mask, (img_x, img_y), self.brush_size, value, -1)
        
        self.update_display()
        
    def create_puppet_mesh(self) -> Optional[LayeredMesh]:
        """Create a LayeredMesh from the current layers"""
        if not self.layers or self.original_image is None:
            messagebox.showerror("Error", "No layers or image available")
            return None
            
        # Prepare segmentation data
        segmentation_masks = {}
        z_order = {}
        
        for layer_name, layer_info in self.layers.items():
            if layer_info.mask is not None and np.any(layer_info.mask > 0):
                segmentation_masks[layer_name] = layer_info.mask
                z_order[layer_name] = layer_info.z_order
                
        if not segmentation_masks:
            messagebox.showerror("Error", "No valid layer masks found")
            return None
            
        try:
            # Create puppet mesh
            puppet_mesh = create_puppet_template_from_segmentation(
                self.original_image,
                segmentation_masks,
                z_order
            )
            
            # Add joint connections
            for layer1, layer2, x, y in self.joints:
                # Find vertex indices for joint location
                # This is simplified - in practice you'd want more sophisticated joint placement
                joint = JointConnection(
                    layer1_vertex=0,  # Placeholder
                    layer2_vertex=0,  # Placeholder
                    weight=1.0
                )
                puppet_mesh.add_joint(joint)
                
            messagebox.showinfo("Success", f"Created puppet mesh with {len(puppet_mesh.layers)} layers")
            return puppet_mesh
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create puppet mesh: {e}")
            return None
            
    def preview_mesh(self):
        """Preview the generated mesh"""
        puppet_mesh = self.create_puppet_mesh()
        if puppet_mesh:
            # Create a simple visualization
            vertices, faces = puppet_mesh.get_combined_mesh()
            
            # Create preview window
            preview_window = tk.Toplevel(self.root)
            preview_window.title("Mesh Preview")
            preview_window.geometry("400x400")
            
            preview_canvas = tk.Canvas(preview_window, bg='white')
            preview_canvas.pack(fill=tk.BOTH, expand=True)
            
            # Draw mesh wireframe
            if len(vertices) > 0:
                # Normalize and scale vertices for display
                min_coords = np.min(vertices, axis=0)
                max_coords = np.max(vertices, axis=0)
                range_coords = max_coords - min_coords
                
                if np.any(range_coords > 0):
                    normalized_vertices = (vertices - min_coords) / range_coords
                    
                    # Scale to canvas size with padding
                    padding = 50
                    canvas_size = 300
                    scaled_vertices = normalized_vertices * canvas_size + padding
                    
                    # Draw triangles
                    for face in faces:
                        if len(face) >= 3:
                            v1, v2, v3 = scaled_vertices[face[:3]]
                            
                            # Draw triangle edges
                            preview_canvas.create_line(v1[0], v1[1], v2[0], v2[1], fill='blue')
                            preview_canvas.create_line(v2[0], v2[1], v3[0], v3[1], fill='blue')
                            preview_canvas.create_line(v3[0], v3[1], v1[0], v1[1], fill='blue')
                            
                    # Draw vertices
                    for vertex in scaled_vertices:
                        x, y = vertex
                        preview_canvas.create_oval(x-2, y-2, x+2, y+2, fill='red')
                        
    def save_template(self):
        """Save the current template"""
        if not self.layers:
            messagebox.showerror("Error", "No layers to save")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Save Template",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")]
        )
        
        if file_path:
            try:
                # Prepare data for saving
                template_data = {
                    'layers': {},
                    'joints': self.joints,
                    'image_path': None  # Could store relative path
                }
                
                for layer_name, layer_info in self.layers.items():
                    layer_data = asdict(layer_info)
                    # Convert mask to list for JSON serialization
                    if layer_info.mask is not None:
                        layer_data['mask'] = layer_info.mask.tolist()
                    template_data['layers'][layer_name] = layer_data
                    
                # Save to file
                with open(file_path, 'w') as f:
                    json.dump(template_data, f, indent=2)
                    
                messagebox.showinfo("Success", "Template saved successfully")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save template: {e}")
                
    def load_template(self):
        """Load a template from file"""
        file_path = filedialog.askopenfilename(
            title="Load Template",
            filetypes=[("JSON files", "*.json")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r') as f:
                    template_data = json.load(f)
                    
                # Clear current layers
                self.layers.clear()
                self.joints.clear()
                
                # Load layers
                for layer_name, layer_data in template_data['layers'].items():
                    layer_info = LayerInfo(
                        name=layer_data['name'],
                        color=tuple(layer_data['color']),
                        z_order=layer_data['z_order'],
                        visible=layer_data.get('visible', True)
                    )
                    
                    # Convert mask from list
                    if layer_data.get('mask'):
                        layer_info.mask = np.array(layer_data['mask'], dtype=np.uint8)
                        
                    self.layers[layer_name] = layer_info
                    
                # Load joints
                self.joints = template_data.get('joints', [])
                
                # Update UI
                self.update_layer_list()
                self.update_display()
                
                # Update joint list
                self.joint_listbox.delete(0, tk.END)
                for layer1, layer2, x, y in self.joints:
                    self.joint_listbox.insert(tk.END, f"{layer1} <-> {layer2}")
                    
                messagebox.showinfo("Success", "Template loaded successfully")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load template: {e}")
                
    def run(self):
        """Run the template creator"""
        self.root.mainloop()


def main():
    """Main function to run the template creator"""
    creator = PuppetTemplateCreator()
    creator.run()


if __name__ == "__main__":
    main()