#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;
using System.Collections.Generic;

namespace ARVRSystems.ARFoundation
{
    /// <summary>
    /// AR image tracking and anchoring system
    /// Tracks reference images and triggers events when detected
    /// Supports image tracking libraries for ARCore and ARKit
    /// 
    /// Usage:
    /// - Attach to AR Session Origin
    /// - Configure reference image library
    /// - Subscribe to tracking events
    /// 
    /// Example:
    /// imageTracker.OnImageDetected += HandleImageDetected;
    /// imageTracker.OnImageLost += HandleImageLost;
    /// ARTrackedImage image = imageTracker.GetTrackedImage("MyMarker");
    /// </summary>
    [RequireComponent(typeof(ARTrackedImageManager))]
    public class ARImageTracker : MonoBehaviour
    {
        [Header("Image Library")]
        [SerializeField] private XRReferenceImageLibrary referenceLibrary;
        [SerializeField] private int maxNumberOfMovingImages = 1;
        
        [Header("Tracking Settings")]
        [SerializeField] private bool trackMultipleImages = true;
        [SerializeField] private float minimumConfidence = 0.5f;
        
        [Header("Visualization")]
        [SerializeField] private GameObject trackedImagePrefab;
        [SerializeField] private bool showTrackingFrame = true;
        [SerializeField] private Material trackingFrameMaterial;
        
        [Header("Content Anchoring")]
        [SerializeField] private bool anchorContentToImages = true;
        [SerializeField] private Dictionary<string, GameObject> imageContentMap = new Dictionary<string, GameObject>();
        
        private ARTrackedImageManager imageManager;
        private Dictionary<TrackableId, ARTrackedImage> trackedImages = new Dictionary<TrackableId, ARTrackedImage>();
        private Dictionary<string, ARTrackedImage> imagesByName = new Dictionary<string, ARTrackedImage>();
        
        // Events
        public System.Action<ARTrackedImage> OnImageDetected;
        public System.Action<ARTrackedImage> OnImageUpdated;
        public System.Action<ARTrackedImage> OnImageLost;
        
        private void Awake()
        {
            imageManager = GetComponent<ARTrackedImageManager>();
            InitializeImageManager();
        }
        
        private void OnEnable()
        {
            imageManager.trackedImagesChanged += OnTrackedImagesChanged;
        }
        
        private void OnDisable()
        {
            imageManager.trackedImagesChanged -= OnTrackedImagesChanged;
        }
        
        private void InitializeImageManager()
        {
            if (referenceLibrary != null)
            {
                imageManager.referenceLibrary = referenceLibrary;
                imageManager.maxNumberOfMovingImages = maxNumberOfMovingImages;
            }
            
            if (trackedImagePrefab != null)
            {
                imageManager.trackedImagePrefab = trackedImagePrefab;
            }
            
            Debug.Log($"AR Image Tracker initialized with {referenceLibrary?.count ?? 0} reference images");
        }
        
        private void OnTrackedImagesChanged(ARTrackedImagesChangedEventArgs args)
        {
            // Handle newly detected images
            foreach (ARTrackedImage image in args.added)
            {
                HandleImageAdded(image);
            }
            
            // Handle updated images
            foreach (ARTrackedImage image in args.updated)
            {
                HandleImageUpdated(image);
            }
            
            // Handle lost images
            foreach (ARTrackedImage image in args.removed)
            {
                HandleImageRemoved(image);
            }
        }
        
        private void HandleImageAdded(ARTrackedImage image)
        {
            if (image.trackingState == TrackingState.Tracking)
            {
                trackedImages[image.trackableId] = image;
                imagesByName[image.referenceImage.name] = image;
                
                SetupImageVisualization(image);
                AnchorContentToImage(image);
                
                OnImageDetected?.Invoke(image);
                Debug.Log($"Image detected: {image.referenceImage.name}");
            }
        }
        
        private void HandleImageUpdated(ARTrackedImage image)
        {
            if (image.trackingState == TrackingState.Tracking)
            {
                trackedImages[image.trackableId] = image;
                imagesByName[image.referenceImage.name] = image;
                UpdateImageVisualization(image);
                OnImageUpdated?.Invoke(image);
            }
            else if (image.trackingState == TrackingState.Limited || 
                     image.trackingState == TrackingState.None)
            {
                // Image tracking lost
                if (trackedImages.ContainsKey(image.trackableId))
                {
                    HandleImageRemoved(image);
                }
            }
        }
        
        private void HandleImageRemoved(ARTrackedImage image)
        {
            if (trackedImages.ContainsKey(image.trackableId))
            {
                trackedImages.Remove(image.trackableId);
                imagesByName.Remove(image.referenceImage.name);
                OnImageLost?.Invoke(image);
                Debug.Log($"Image lost: {image.referenceImage.name}");
            }
        }
        
        private void SetupImageVisualization(ARTrackedImage image)
        {
            if (!showTrackingFrame)
                return;
            
            // Create tracking frame visualization
            GameObject frame = GameObject.CreatePrimitive(PrimitiveType.Quad);
            frame.transform.SetParent(image.transform);
            frame.transform.localPosition = Vector3.zero;
            frame.transform.localRotation = Quaternion.identity;
            frame.transform.localScale = new Vector3(
                image.referenceImage.size.x,
                image.referenceImage.size.y,
                1f
            );
            
            if (trackingFrameMaterial != null)
            {
                frame.GetComponent<MeshRenderer>().material = trackingFrameMaterial;
            }
            
            // Disable collider
            Destroy(frame.GetComponent<Collider>());
        }
        
        private void UpdateImageVisualization(ARTrackedImage image)
        {
            // Update visualization if needed
            // Scale, position, or effects based on tracking quality
        }
        
        private void AnchorContentToImage(ARTrackedImage image)
        {
            if (!anchorContentToImages)
                return;
            
            string imageName = image.referenceImage.name;
            if (imageContentMap.ContainsKey(imageName))
            {
                GameObject content = imageContentMap[imageName];
                if (content != null)
                {
                    // Instantiate or move content to image position
                    GameObject instance = Instantiate(content, image.transform);
                    instance.transform.localPosition = Vector3.zero;
                    instance.transform.localRotation = Quaternion.identity;
                }
            }
        }
        
        /// <summary>
        /// Get tracked image by reference image name
        /// </summary>
        public ARTrackedImage GetTrackedImage(string imageName)
        {
            return imagesByName.ContainsKey(imageName) ? imagesByName[imageName] : null;
        }
        
        /// <summary>
        /// Get all currently tracked images
        /// </summary>
        public List<ARTrackedImage> GetAllTrackedImages()
        {
            return new List<ARTrackedImage>(trackedImages.Values);
        }
        
        /// <summary>
        /// Check if specific image is currently tracked
        /// </summary>
        public bool IsImageTracked(string imageName)
        {
            return imagesByName.ContainsKey(imageName) && 
                   imagesByName[imageName].trackingState == TrackingState.Tracking;
        }
        
        /// <summary>
        /// Register content to be anchored to specific image
        /// </summary>
        public void RegisterImageContent(string imageName, GameObject content)
        {
            imageContentMap[imageName] = content;
        }
        
        /// <summary>
        /// Unregister content for specific image
        /// </summary>
        public void UnregisterImageContent(string imageName)
        {
            imageContentMap.Remove(imageName);
        }
        
        /// <summary>
        /// Get tracking quality for specific image
        /// </summary>
        public TrackingState GetImageTrackingState(string imageName)
        {
            if (imagesByName.ContainsKey(imageName))
            {
                return imagesByName[imageName].trackingState;
            }
            return TrackingState.None;
        }
        
        /// <summary>
        /// Set maximum number of simultaneously tracked moving images
        /// </summary>
        public void SetMaxMovingImages(int max)
        {
            maxNumberOfMovingImages = max;
            imageManager.maxNumberOfMovingImages = max;
        }
        
        /// <summary>
        /// Get total number of tracked images
        /// </summary>
        public int GetTrackedImageCount() => trackedImages.Count;
        
        /// <summary>
        /// Clear all tracked images
        /// </summary>
        public void ClearTrackedImages()
        {
            trackedImages.Clear();
            imagesByName.Clear();
        }
    }
}
#endif
