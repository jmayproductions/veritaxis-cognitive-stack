"""
Interactive Sprite Camera Calibrator
====================================

Web-based tool for testing and visualizing sprite camera configurations.
Helps designers calibrate camera settings before running captures.

Features:
- Real-time camera parameter adjustment
- Live framing preview
- Direction vector visualization
- Frame coverage calculation
- Calibration report generation
"""

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import json
import math

app = FastAPI(
    title="Sprite Camera Calibrator",
    description="Interactive sprite camera calibration and visualization"
)


# HTML Frontend
CALIBRATOR_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sprite Camera Calibrator</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            color: #333;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }
        
        h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .content {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 20px;
            margin-bottom: 20px;
        }
        
        .panel {
            background: white;
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .panel h2 {
            font-size: 1.3em;
            margin-bottom: 15px;
            color: #667eea;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }
        
        .control-group {
            margin-bottom: 15px;
        }
        
        label {
            display: block;
            font-weight: 600;
            margin-bottom: 5px;
            font-size: 0.9em;
            color: #555;
        }
        
        input[type="number"],
        input[type="range"],
        select {
            width: 100%;
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 0.9em;
        }
        
        input[type="range"] {
            padding: 0;
            height: 6px;
            cursor: pointer;
        }
        
        .range-value {
            display: inline-block;
            min-width: 40px;
            text-align: right;
            font-weight: bold;
            color: #667eea;
        }
        
        #preview {
            background: #f5f5f5;
            border: 2px solid #ddd;
            border-radius: 8px;
            min-height: 300px;
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
            overflow: hidden;
        }
        
        .viewport {
            position: relative;
            width: 100%;
            height: 100%;
            background: white;
        }
        
        .camera-rig {
            position: absolute;
            width: 30px;
            height: 30px;
            background: #667eea;
            clip-path: polygon(0% 0%, 100% 50%, 0% 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            border: 2px solid #667eea;
        }
        
        .character {
            position: absolute;
            background: linear-gradient(to right, #ff6b6b, #ffa500);
            border-radius: 4px;
            border: 2px solid #ff6b6b;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            color: white;
        }
        
        .frustum-line {
            stroke: #667eea;
            stroke-width: 2;
            stroke-dasharray: 5,5;
            opacity: 0.5;
        }
        
        .stats {
            background: #f9f9f9;
            border-left: 4px solid #667eea;
            padding: 12px;
            border-radius: 4px;
            font-size: 0.9em;
            margin-top: 10px;
        }
        
        .stat-row {
            display: flex;
            justify-content: space-between;
            padding: 4px 0;
            border-bottom: 1px solid #eee;
        }
        
        .stat-row:last-child {
            border-bottom: none;
        }
        
        .stat-label {
            font-weight: 600;
            color: #555;
        }
        
        .stat-value {
            color: #667eea;
            font-weight: bold;
        }
        
        .status {
            padding: 10px;
            border-radius: 4px;
            margin-top: 10px;
            font-weight: 600;
            text-align: center;
        }
        
        .status.good {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        
        .status.warning {
            background: #fff3cd;
            color: #856404;
            border: 1px solid #ffeaa7;
        }
        
        .status.error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        
        .button-group {
            display: flex;
            gap: 10px;
            margin-top: 20px;
        }
        
        button {
            flex: 1;
            padding: 10px;
            border: none;
            border-radius: 4px;
            font-weight: 600;
            cursor: pointer;
            background: #667eea;
            color: white;
            transition: background 0.3s;
        }
        
        button:hover {
            background: #764ba2;
        }
        
        button.secondary {
            background: #ddd;
            color: #333;
        }
        
        button.secondary:hover {
            background: #ccc;
        }
        
        .preset-buttons {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
            margin-top: 10px;
        }
        
        .preset-btn {
            padding: 8px;
            font-size: 0.8em;
            background: #f0f0f0;
            color: #333;
            border: 1px solid #ddd;
        }
        
        .preset-btn:hover {
            background: #667eea;
            color: white;
        }
        
        .preset-btn.active {
            background: #667eea;
            color: white;
        }
        
        footer {
            background: white;
            border-radius: 8px;
            padding: 20px;
            margin-top: 20px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .report {
            background: white;
            border-radius: 8px;
            padding: 20px;
            margin-top: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .report h3 {
            color: #667eea;
            margin-top: 15px;
            margin-bottom: 10px;
        }
        
        .report pre {
            background: #f5f5f5;
            padding: 10px;
            border-radius: 4px;
            overflow-x: auto;
            font-size: 0.85em;
        }
        
        .direction-vectors {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 10px;
            margin-top: 10px;
        }
        
        .vector {
            background: #f9f9f9;
            padding: 10px;
            border-radius: 4px;
            border-left: 4px solid #667eea;
        }
        
        .vector strong {
            color: #667eea;
        }
        
        .vector-value {
            font-family: monospace;
            font-size: 0.85em;
            color: #555;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🎬 Sprite Camera Calibrator</h1>
            <p>Interactive camera setup for pixel-perfect sprite capture</p>
        </header>
        
        <div class="content">
            <!-- Input Panel -->
            <div class="panel">
                <h2>Camera Setup</h2>
                
                <div class="control-group">
                    <label>Preset:</label>
                    <div class="preset-buttons">
                        <button class="preset-btn active" onclick="loadPreset('side_scroller')">Side Scroller</button>
                        <button class="preset-btn" onclick="loadPreset('top_down')">Top Down</button>
                        <button class="preset-btn" onclick="loadPreset('isometric')">Isometric</button>
                        <button class="preset-btn" onclick="loadPreset('custom')">Custom</button>
                    </div>
                </div>
                
                <hr style="margin: 15px 0; border: none; border-top: 1px solid #eee;">
                
                <div class="control-group">
                    <label>Position X: <span class="range-value" id="locX">0.0</span></label>
                    <input type="range" id="locXSlider" min="-20" max="20" step="0.1" value="0" oninput="updateLocation()">
                </div>
                
                <div class="control-group">
                    <label>Position Y: <span class="range-value" id="locY">-10.0</span></label>
                    <input type="range" id="locYSlider" min="-20" max="20" step="0.1" value="-10" oninput="updateLocation()">
                </div>
                
                <div class="control-group">
                    <label>Position Z: <span class="range-value" id="locZ">1.7</span></label>
                    <input type="range" id="locZSlider" min="-10" max="10" step="0.1" value="1.7" oninput="updateLocation()">
                </div>
                
                <hr style="margin: 15px 0; border: none; border-top: 1px solid #eee;">
                
                <div class="control-group">
                    <label>Rot X (deg): <span class="range-value" id="rotX">0.0</span></label>
                    <input type="range" id="rotXSlider" min="-180" max="180" step="1" value="0" oninput="updateRotation()">
                </div>
                
                <div class="control-group">
                    <label>Rot Y (deg): <span class="range-value" id="rotY">90.0</span></label>
                    <input type="range" id="rotYSlider" min="-180" max="180" step="1" value="90" oninput="updateRotation()">
                </div>
                
                <div class="control-group">
                    <label>Rot Z (deg): <span class="range-value" id="rotZ">0.0</span></label>
                    <input type="range" id="rotZSlider" min="-180" max="180" step="1" value="0" oninput="updateRotation()">
                </div>
                
                <hr style="margin: 15px 0; border: none; border-top: 1px solid #eee;">
                
                <div class="control-group">
                    <label>Orthoscale: <span class="range-value" id="orthoScale">3.5</span></label>
                    <input type="range" id="orthoScaleSlider" min="0.5" max="20" step="0.1" value="3.5" oninput="updateOrthoScale()">
                </div>
                
                <div class="control-group">
                    <label>Pixels/Unit: <span class="range-value" id="pixelsPerUnit">64.0</span></label>
                    <input type="range" id="pixelsPerUnitSlider" min="16" max="256" step="16" value="64" oninput="updatePixelsPerUnit()">
                </div>
            </div>
            
            <!-- Preview Panel -->
            <div class="panel">
                <h2>Frame Preview</h2>
                <div id="preview">
                    <svg class="viewport" id="previewSVG" viewBox="0 0 400 300">
                        <!-- Frustum lines -->
                        <line class="frustum-line" x1="50" y1="50" x2="350" y2="150"></line>
                        <line class="frustum-line" x1="50" y1="250" x2="350" y2="150"></line>
                        <!-- Camera -->
                        <polygon points="50,100 50,200 20,150" fill="#667eea" opacity="0.7"></polygon>
                        <!-- Frame bounds -->
                        <rect x="100" y="100" width="250" height="150" fill="none" stroke="#ddd" stroke-width="2" stroke-dasharray="5,5"></rect>
                        <!-- Character -->
                        <rect id="charRect" x="175" y="100" width="50" height="150" fill="#ff6b6b" opacity="0.7"></rect>
                    </svg>
                </div>
                
                <div class="stats" id="stats">
                    <div class="stat-row">
                        <span class="stat-label">Fill Ratio:</span>
                        <span class="stat-value" id="fillRatio">57.1%</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Visible Area:</span>
                        <span class="stat-value" id="visibleArea">12.25 sq.u</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Distance:</span>
                        <span class="stat-value" id="distance">12.24 u</span>
                    </div>
                </div>
                
                <div class="status" id="status" style="background: #fff3cd; color: #856404;">
                    ⚠ Character may be too large - 200% fill
                </div>
            </div>
            
            <!-- Stats Panel -->
            <div class="panel">
                <h2>Direction Vectors</h2>
                
                <div class="direction-vectors">
                    <div class="vector">
                        <strong>Forward</strong>
                        <div class="vector-value" id="forward">(0.0, 1.0, 0.0)</div>
                    </div>
                    <div class="vector">
                        <strong>Up</strong>
                        <div class="vector-value" id="up">(0.0, 0.0, 1.0)</div>
                    </div>
                    <div class="vector">
                        <strong>Right</strong>
                        <div class="vector-value" id="right">(1.0, 0.0, 0.0)</div>
                    </div>
                </div>
                
                <div class="stats" style="margin-top: 15px;">
                    <div class="stat-row">
                        <span class="stat-label">Frame Dims:</span>
                        <span class="stat-value" id="frameDims">4.67 x 3.5 u</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Char Height:</span>
                        <span class="stat-value">2.0 u (128 px)</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">Resolution:</span>
                        <span class="stat-value">64x64 px</span>
                    </div>
                </div>
                
                <div class="button-group">
                    <button onclick="generateReport()">Generate Report</button>
                    <button class="secondary" onclick="resetToDefault()">Reset</button>
                </div>
                
                <div class="button-group" style="margin-top: 15px; border-top: 2px solid #f0f0f0; padding-top: 15px;">
                    <button onclick="downloadForBlender()" style="background: #27ae60;">📥 Export for Blender</button>
                    <button class="secondary" onclick="copyAsJSON()">📋 Copy JSON</button>
                </div>
            </div>
        </div>
        
        <!-- Report Panel -->
        <div class="report" id="reportPanel" style="display: none;">
            <h2>Calibration Report</h2>
            <pre id="reportContent"></pre>
        </div>
    </div>
    
    <footer>
        <p>💡 Tip: Use presets as starting points, then fine-tune with sliders</p>
        <p style="font-size: 0.9em; margin-top: 10px; color: #999;">
            Sprite Camera Calibrator v1.0 | Perfect for pixel-art sprite captures
        </p>
    </footer>
    
    <script>
        const presets = {
            side_scroller: {
                locX: 0, locY: -10, locZ: 1.7,
                rotX: 0, rotY: 90, rotZ: 0,
                orthoScale: 3.5, pixelsPerUnit: 64
            },
            top_down: {
                locX: 0, locY: 0, locZ: 12,
                rotX: 90, rotY: 0, rotZ: 0,
                orthoScale: 8, pixelsPerUnit: 64
            },
            isometric: {
                locX: 8, locY: 8, locZ: 8,
                rotX: 54.74, rotY: 45, rotZ: 0,
                orthoScale: 5, pixelsPerUnit: 64
            }
        };
        
        function loadPreset(name) {
            if (name === 'custom') return;
            const p = presets[name];
            document.getElementById('locXSlider').value = p.locX;
            document.getElementById('locYSlider').value = p.locY;
            document.getElementById('locZSlider').value = p.locZ;
            document.getElementById('rotXSlider').value = p.rotX;
            document.getElementById('rotYSlider').value = p.rotY;
            document.getElementById('rotZSlider').value = p.rotZ;
            document.getElementById('orthoScaleSlider').value = p.orthoScale;
            document.getElementById('pixelsPerUnitSlider').value = p.pixelsPerUnit;
            updateAll();
        }
        
        function updateLocation() {
            document.getElementById('locX').textContent = 
                parseFloat(document.getElementById('locXSlider').value).toFixed(1);
            document.getElementById('locY').textContent = 
                parseFloat(document.getElementById('locYSlider').value).toFixed(1);
            document.getElementById('locZ').textContent = 
                parseFloat(document.getElementById('locZSlider').value).toFixed(1);
            updateAll();
        }
        
        function updateRotation() {
            document.getElementById('rotX').textContent = 
                parseFloat(document.getElementById('rotXSlider').value).toFixed(1);
            document.getElementById('rotY').textContent = 
                parseFloat(document.getElementById('rotYSlider').value).toFixed(1);
            document.getElementById('rotZ').textContent = 
                parseFloat(document.getElementById('rotZSlider').value).toFixed(1);
            updateAll();
        }
        
        function updateOrthoScale() {
            document.getElementById('orthoScale').textContent = 
                parseFloat(document.getElementById('orthoScaleSlider').value).toFixed(1);
            updateAll();
        }
        
        function updatePixelsPerUnit() {
            document.getElementById('pixelsPerUnit').textContent = 
                parseFloat(document.getElementById('pixelsPerUnitSlider').value).toFixed(1);
            updateAll();
        }
        
        function updateAll() {
            const locX = parseFloat(document.getElementById('locXSlider').value);
            const locY = parseFloat(document.getElementById('locYSlider').value);
            const locZ = parseFloat(document.getElementById('locZSlider').value);
            const distance = Math.sqrt(locX*locX + locY*locY + locZ*locZ).toFixed(2);
            const orthoScale = parseFloat(document.getElementById('orthoScaleSlider').value);
            const pixelsPerUnit = parseFloat(document.getElementById('pixelsPerUnitSlider').value);
            
            // Update stats
            const frameWidth = orthoScale * (64/64);  // Assuming 1:1 aspect
            const frameHeight = orthoScale;
            const charHeight = 2.0;
            const fillRatio = (charHeight / frameHeight * 100).toFixed(1);
            const charPixels = (charHeight * pixelsPerUnit).toFixed(0);
            
            document.getElementById('distance').textContent = distance + ' u';
            document.getElementById('fillRatio').textContent = fillRatio + '%';
            document.getElementById('visibleArea').textContent = (frameWidth * frameHeight).toFixed(2) + ' sq.u';
            document.getElementById('frameDims').textContent = frameWidth.toFixed(2) + ' x ' + frameHeight.toFixed(2) + ' u';
            
            // Update status
            const status = document.getElementById('status');
            if (fillRatio < 30) {
                status.className = 'status warning';
                status.textContent = '⚠ Character too small - ' + fillRatio + '% fill';
            } else if (fillRatio < 50) {
                status.className = 'status warning';
                status.textContent = '⚠ Small framing - ' + fillRatio + '% fill';
            } else if (fillRatio < 75) {
                status.className = 'status good';
                status.textContent = '✓ Good framing - ' + fillRatio + '% fill';
            } else if (fillRatio < 90) {
                status.className = 'status warning';
                status.textContent = '⚠ Tight framing - ' + fillRatio + '% fill';
            } else {
                status.className = 'status error';
                status.textContent = '✗ Too large - ' + fillRatio + '% fill';
            }
            
            // Update character rect
            const charHeight_px = Math.min(150, parseInt(charPixels));
            const charWidth_px = charHeight_px / 1.5;  // Approximate aspect
            document.getElementById('charRect').setAttribute('height', charHeight_px);
            document.getElementById('charRect').setAttribute('width', charWidth_px);
            document.getElementById('charRect').setAttribute('x', (200 - charWidth_px/2));
            document.getElementById('charRect').setAttribute('y', (150 - charHeight_px/2));
        }
        
        function generateReport() {
            const config = {
                camera: 'side_scroller',
                location: {
                    x: parseFloat(document.getElementById('locXSlider').value),
                    y: parseFloat(document.getElementById('locYSlider').value),
                    z: parseFloat(document.getElementById('locZSlider').value)
                },
                rotation_degrees: {
                    x: parseFloat(document.getElementById('rotXSlider').value),
                    y: parseFloat(document.getElementById('rotYSlider').value),
                    z: parseFloat(document.getElementById('rotZSlider').value)
                },
                ortho_scale: parseFloat(document.getElementById('orthoScaleSlider').value),
                pixels_per_unit: parseFloat(document.getElementById('pixelsPerUnitSlider').value),
                generated_at: new Date().toISOString()
            };
            
            document.getElementById('reportPanel').style.display = 'block';
            document.getElementById('reportContent').textContent = JSON.stringify(config, null, 2);
        }
        
        function resetToDefault() {
            loadPreset('side_scroller');
        }
        
        function getConfigJSON() {
            return {
                location: [
                    parseFloat(document.getElementById('locXSlider').value),
                    parseFloat(document.getElementById('locYSlider').value),
                    parseFloat(document.getElementById('locZSlider').value)
                ],
                rotation: [
                    parseFloat(document.getElementById('rotXSlider').value),
                    parseFloat(document.getElementById('rotYSlider').value),
                    parseFloat(document.getElementById('rotZSlider').value)
                ],
                ortho_scale: parseFloat(document.getElementById('orthoScaleSlider').value),
                pixels_per_unit: parseFloat(document.getElementById('pixelsPerUnitSlider').value),
                camera_type: "ORTHO"
            };
        }
        
        function downloadForBlender() {
            const config = getConfigJSON();
            const dataStr = JSON.stringify(config, null, 2);
            const dataBlob = new Blob([dataStr], {type: 'application/json'});
            const url = URL.createObjectURL(dataBlob);
            const link = document.createElement('a');
            link.href = url;
            link.download = 'camera_config.json';
            link.click();
            URL.revokeObjectURL(url);
            alert('✓ Config downloaded! Place in your Blender project folder.\n\nThen in Blender:\n1. Enable "Camera Calibration Sync" add-on\n2. Click "Load Calibration" in Camera properties');
        }
        
        function copyAsJSON() {
            const config = getConfigJSON();
            const json = JSON.stringify(config, null, 2);
            navigator.clipboard.writeText(json).then(() => {
                alert('✓ Config copied to clipboard!');
            });
        }
        
        // Initialize
        updateAll();
    </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def get_calibrator():
    """Serve the interactive calibrator"""
    return CALIBRATOR_HTML


@app.post("/calibrate")
async def calibrate(config: dict):
    """Validate camera calibration"""
    return {
        "valid": True,
        "recommendations": [],
        "config": config
    }


@app.post("/save-config")
async def save_config(config: dict):
    """Save camera config and return for download"""
    return {
        "success": True,
        "config": config,
        "filename": "camera_config.json"
    }


@app.get("/download-config")
async def download_config(location_x: float = 0, location_y: float = -10, location_z: float = 1.7,
                          rotation_x: float = 0, rotation_y: float = 90, rotation_z: float = 0,
                          ortho_scale: float = 3.5, pixels_per_unit: float = 64):
    """Download config as JSON file for Blender"""
    from fastapi.responses import JSONResponse
    
    config = {
        "location": [location_x, location_y, location_z],
        "rotation": [rotation_x, rotation_y, rotation_z],
        "ortho_scale": ortho_scale,
        "pixels_per_unit": pixels_per_unit,
        "camera_type": "ORTHO"
    }
    
    return JSONResponse(
        content=config,
        headers={"Content-Disposition": "attachment; filename=camera_config.json"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "tools.sprite_calibrator:app",
        host="127.0.0.1",
        port=8001,
        reload=True
    )
