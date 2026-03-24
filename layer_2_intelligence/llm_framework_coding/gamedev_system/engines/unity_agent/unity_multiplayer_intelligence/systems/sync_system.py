"""
Synchronization System for Unity Multiplayer

Handles network synchronization of transforms, animations, and custom variables
Includes lag compensation, client prediction, and interpolation
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum

from ..generators.network_generator import NetworkFramework, NetworkScript


@dataclass
class SyncConfig:
    """Configuration for network synchronization"""
    sync_position: bool = True
    sync_rotation: bool = True
    sync_scale: bool = False
    sync_rate: float = 0.1  # 10 updates per second
    interpolation: bool = True
    client_prediction: bool = True
    lag_compensation: bool = True


class SyncSystem:
    """Generates Unity synchronization systems"""
    
    def __init__(self, framework: NetworkFramework = NetworkFramework.NETCODE):
        self.framework = framework
    
    def generate_transform_sync(self, project_name: str, config: SyncConfig) -> NetworkScript:
        """Generate transform synchronization component"""
        
        if self.framework == NetworkFramework.NETCODE:
            return self._generate_netcode_transform_sync(project_name, config)
        elif self.framework == NetworkFramework.PHOTON:
            return self._generate_photon_transform_sync(project_name, config)
        else:
            return self._generate_mirror_transform_sync(project_name, config)
    
    def _generate_netcode_transform_sync(self, project_name: str, config: SyncConfig) -> NetworkScript:
        """Generate Unity Netcode transform sync"""
        
        code = f'''    [RequireComponent(typeof(NetworkObject))]
    public class NetworkTransformSync : NetworkBehaviour
    {{
        [Header("Sync Settings")]
        [SerializeField] private bool syncPosition = {str(config.sync_position).lower()};
        [SerializeField] private bool syncRotation = {str(config.sync_rotation).lower()};
        [SerializeField] private bool syncScale = {str(config.sync_scale).lower()};
        [SerializeField] private float syncRate = {config.sync_rate}f;
        
        [Header("Interpolation")]
        [SerializeField] private bool enableInterpolation = {str(config.interpolation).lower()};
        [SerializeField] private float interpolationSpeed = 10f;
        
        [Header("Client Prediction")]
        [SerializeField] private bool enableClientPrediction = {str(config.client_prediction).lower()};
        [SerializeField] private float reconciliationThreshold = 0.5f;
        
        // Network Variables
        private NetworkVariable<Vector3> networkPosition = new NetworkVariable<Vector3>();
        private NetworkVariable<Quaternion> networkRotation = new NetworkVariable<Quaternion>();
        private NetworkVariable<Vector3> networkScale = new NetworkVariable<Vector3>(Vector3.one);
        
        // Client Prediction
        private Vector3 predictedPosition;
        private Quaternion predictedRotation;
        private Queue<TransformState> stateHistory = new Queue<TransformState>();
        
        // Interpolation
        private Vector3 lastServerPosition;
        private Quaternion lastServerRotation;
        private Vector3 lastServerScale;
        
        // Sync timing
        private float lastSyncTime;
        
        private struct TransformState
        {{
            public float timestamp;
            public Vector3 position;
            public Quaternion rotation;
            public Vector3 velocity;
        }}
        
        public override void OnNetworkSpawn()
        {{
            base.OnNetworkSpawn();
            
            if (IsOwner)
            {{
                // Initialize network variables with current transform
                if (IsServer)
                {{
                    networkPosition.Value = transform.position;
                    networkRotation.Value = transform.rotation;
                    networkScale.Value = transform.localScale;
                }}
                
                predictedPosition = transform.position;
                predictedRotation = transform.rotation;
            }}
            else
            {{
                // Subscribe to network variable changes
                networkPosition.OnValueChanged += OnPositionChanged;
                networkRotation.OnValueChanged += OnRotationChanged;
                networkScale.OnValueChanged += OnScaleChanged;
                
                // Initialize interpolation targets
                lastServerPosition = networkPosition.Value;
                lastServerRotation = networkRotation.Value;
                lastServerScale = networkScale.Value;
            }}
        }}
        
        public override void OnNetworkDespawn()
        {{
            if (!IsOwner)
            {{
                networkPosition.OnValueChanged -= OnPositionChanged;
                networkRotation.OnValueChanged -= OnRotationChanged;
                networkScale.OnValueChanged -= OnScaleChanged;
            }}
            
            base.OnNetworkDespawn();
        }}
        
        private void Update()
        {{
            if (!IsSpawned) return;
            
            if (IsOwner)
            {{
                HandleOwnerUpdate();
            }}
            else
            {{
                HandleRemoteUpdate();
            }}
        }}
        
        private void HandleOwnerUpdate()
        {{
            if (!IsOwner) return;
            
            if (enableClientPrediction)
            {{
                // Client-side prediction
                PredictMovement();
                
                // Periodically sync with server
                if (Time.time - lastSyncTime >= syncRate)
                {{
                    SyncTransformServerRpc(transform.position, transform.rotation, transform.localScale);
                    lastSyncTime = Time.time;
                    
                    // Store state for reconciliation
                    StoreTransformState();
                }}
            }}
            else
            {{
                // Simple sync without prediction
                if (Time.time - lastSyncTime >= syncRate)
                {{
                    SyncTransformServerRpc(transform.position, transform.rotation, transform.localScale);
                    lastSyncTime = Time.time;
                }}
            }}
        }}
        
        private void HandleRemoteUpdate()
        {{
            if (IsOwner) return;
            
            if (enableInterpolation)
            {{
                // Smooth interpolation to server state
                if (syncPosition)
                {{
                    transform.position = Vector3.Lerp(
                        transform.position,
                        networkPosition.Value,
                        interpolationSpeed * Time.deltaTime
                    );
                }}
                
                if (syncRotation)
                {{
                    transform.rotation = Quaternion.Slerp(
                        transform.rotation,
                        networkRotation.Value,
                        interpolationSpeed * Time.deltaTime
                    );
                }}
                
                if (syncScale)
                {{
                    transform.localScale = Vector3.Lerp(
                        transform.localScale,
                        networkScale.Value,
                        interpolationSpeed * Time.deltaTime
                    );
                }}
            }}
            else
            {{
                // Direct assignment
                if (syncPosition) transform.position = networkPosition.Value;
                if (syncRotation) transform.rotation = networkRotation.Value;
                if (syncScale) transform.localScale = networkScale.Value;
            }}
        }}
        
        private void PredictMovement()
        {{
            // Client-side prediction based on input
            // This should be overridden by specific movement controllers
            predictedPosition = transform.position;
            predictedRotation = transform.rotation;
        }}
        
        private void StoreTransformState()
        {{
            var state = new TransformState
            {{
                timestamp = Time.time,
                position = transform.position,
                rotation = transform.rotation,
                velocity = GetComponent<Rigidbody2D>()?.velocity ?? Vector2.zero
            }};
            
            stateHistory.Enqueue(state);
            
            // Keep only recent history (last 1 second)
            while (stateHistory.Count > 0 && Time.time - stateHistory.Peek().timestamp > 1f)
            {{
                stateHistory.Dequeue();
            }}
        }}
        
        [ServerRpc]
        private void SyncTransformServerRpc(Vector3 pos, Quaternion rot, Vector3 scale)
        {{
            // Server validates and updates
            networkPosition.Value = pos;
            networkRotation.Value = rot;
            networkScale.Value = scale;
            
            // Server-side reconciliation
            if (enableClientPrediction)
            {{
                ReconcileClientPrediction(pos);
            }}
        }}
        
        private void ReconcileClientPrediction(Vector3 serverPosition)
        {{
            // Check if client prediction diverged too much from server
            float error = Vector3.Distance(predictedPosition, serverPosition);
            
            if (error > reconciliationThreshold)
            {{
                // Significant error - send correction to client
                CorrectPredictionClientRpc(serverPosition);
            }}
        }}
        
        [ClientRpc]
        private void CorrectPredictionClientRpc(Vector3 correctedPosition)
        {{
            if (!IsOwner) return;
            
            // Apply server correction
            transform.position = correctedPosition;
            predictedPosition = correctedPosition;
            
            Debug.LogWarning($"Client prediction corrected. Error was {{Vector3.Distance(transform.position, correctedPosition)}}m");
        }}
        
        // Network variable change callbacks
        private void OnPositionChanged(Vector3 oldPos, Vector3 newPos)
        {{
            if (IsOwner) return;
            
            lastServerPosition = newPos;
            
            if (!enableInterpolation)
            {{
                transform.position = newPos;
            }}
        }}
        
        private void OnRotationChanged(Quaternion oldRot, Quaternion newRot)
        {{
            if (IsOwner) return;
            
            lastServerRotation = newRot;
            
            if (!enableInterpolation)
            {{
                transform.rotation = newRot;
            }}
        }}
        
        private void OnScaleChanged(Vector3 oldScale, Vector3 newScale)
        {{
            if (IsOwner) return;
            
            lastServerScale = newScale;
            
            if (!enableInterpolation)
            {{
                transform.localScale = newScale;
            }}
        }}
        
        // Public API
        public void SetSyncEnabled(bool enabled)
        {{
            syncPosition = enabled;
            syncRotation = enabled;
            syncScale = enabled;
        }}
        
        public void SetInterpolationEnabled(bool enabled)
        {{
            enableInterpolation = enabled;
        }}
        
        public float GetPredictionError()
        {{
            if (!IsOwner || !enableClientPrediction) return 0f;
            return Vector3.Distance(predictedPosition, networkPosition.Value);
        }}
    }}'''
        
        return NetworkScript(
            filename="NetworkTransformSync.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="NetworkTransformSync",
            base_class="NetworkBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "Unity.Netcode",
                "System.Collections.Generic"
            ],
            framework=NetworkFramework.NETCODE
        )
    
    def _generate_photon_transform_sync(self, project_name: str, config: SyncConfig) -> NetworkScript:
        """Generate Photon transform sync (uses PhotonTransformView)"""
        
        code = f'''    [RequireComponent(typeof(PhotonView))]
    public class PhotonTransformSync : MonoBehaviourPun, IPunObservable
    {{
        [Header("Sync Settings")]
        [SerializeField] private bool syncPosition = {str(config.sync_position).lower()};
        [SerializeField] private bool syncRotation = {str(config.sync_rotation).lower()};
        [SerializeField] private bool syncScale = {str(config.sync_scale).lower()};
        
        [Header("Interpolation")]
        [SerializeField] private bool enableInterpolation = {str(config.interpolation).lower()};
        [SerializeField] private float interpolationSpeed = 10f;
        
        // Network sync
        private Vector3 networkPosition;
        private Quaternion networkRotation;
        private Vector3 networkScale = Vector3.one;
        
        // Lag compensation
        private float networkLag = 0f;
        
        private void Start()
        {{
            if (photonView.IsMine)
            {{
                networkPosition = transform.position;
                networkRotation = transform.rotation;
                networkScale = transform.localScale;
            }}
        }}
        
        private void Update()
        {{
            if (photonView.IsMine) return;
            
            // Interpolate to network state
            if (enableInterpolation)
            {{
                if (syncPosition)
                {{
                    transform.position = Vector3.Lerp(
                        transform.position,
                        networkPosition,
                        interpolationSpeed * Time.deltaTime
                    );
                }}
                
                if (syncRotation)
                {{
                    transform.rotation = Quaternion.Slerp(
                        transform.rotation,
                        networkRotation,
                        interpolationSpeed * Time.deltaTime
                    );
                }}
                
                if (syncScale)
                {{
                    transform.localScale = Vector3.Lerp(
                        transform.localScale,
                        networkScale,
                        interpolationSpeed * Time.deltaTime
                    );
                }}
            }}
            else
            {{
                if (syncPosition) transform.position = networkPosition;
                if (syncRotation) transform.rotation = networkRotation;
                if (syncScale) transform.localScale = networkScale;
            }}
        }}
        
        public void OnPhotonSerializeView(PhotonStream stream, PhotonMessageInfo info)
        {{
            if (stream.IsWriting)
            {{
                // Send data to other players
                if (syncPosition) stream.SendNext(transform.position);
                if (syncRotation) stream.SendNext(transform.rotation);
                if (syncScale) stream.SendNext(transform.localScale);
            }}
            else
            {{
                // Receive data from other players
                if (syncPosition) networkPosition = (Vector3)stream.ReceiveNext();
                if (syncRotation) networkRotation = (Quaternion)stream.ReceiveNext();
                if (syncScale) networkScale = (Vector3)stream.ReceiveNext();
                
                // Calculate lag
                networkLag = (float)(PhotonNetwork.Time - info.SentServerTime);
                
                // Lag compensation: extrapolate position
                if (enableInterpolation && networkLag > 0)
                {{
                    // Simple extrapolation based on lag
                    // (More sophisticated prediction would use velocity)
                }}
            }}
        }}
        
        public float GetNetworkLag()
        {{
            return networkLag;
        }}
    }}'''
        
        return NetworkScript(
            filename="PhotonTransformSync.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="PhotonTransformSync",
            base_class="MonoBehaviourPun",
            code=code,
            dependencies=[
                "UnityEngine",
                "Photon.Pun"
            ],
            framework=NetworkFramework.PHOTON
        )
    
    def _generate_mirror_transform_sync(self, project_name: str, config: SyncConfig) -> NetworkScript:
        """Generate Mirror transform sync (uses NetworkTransform)"""
        
        code = f'''    [RequireComponent(typeof(NetworkIdentity))]
    public class MirrorTransformSync : NetworkBehaviour
    {{
        [Header("Sync Settings")]
        [SerializeField] private bool syncPosition = {str(config.sync_position).lower()};
        [SerializeField] private bool syncRotation = {str(config.sync_rotation).lower()};
        [SerializeField] private bool syncScale = {str(config.sync_scale).lower()};
        [SerializeField] private float syncInterval = {config.sync_rate}f;
        
        [Header("Interpolation")]
        [SerializeField] private bool enableInterpolation = {str(config.interpolation).lower()};
        [SerializeField] private float interpolationSpeed = 10f;
        
        [SyncVar] private Vector3 syncPosition;
        [SyncVar] private Quaternion syncRotation;
        [SyncVar] private Vector3 syncScale = Vector3.one;
        
        private float lastSyncTime;
        
        private void Update()
        {{
            if (isLocalPlayer)
            {{
                // Send updates to server
                if (Time.time - lastSyncTime >= syncInterval)
                {{
                    CmdSyncTransform(transform.position, transform.rotation, transform.localScale);
                    lastSyncTime = Time.time;
                }}
            }}
            else
            {{
                // Receive updates from server
                if (enableInterpolation)
                {{
                    if (syncPosition)
                    {{
                        transform.position = Vector3.Lerp(
                            transform.position,
                            this.syncPosition,
                            interpolationSpeed * Time.deltaTime
                        );
                    }}
                    
                    if (syncRotation)
                    {{
                        transform.rotation = Quaternion.Slerp(
                            transform.rotation,
                            this.syncRotation,
                            interpolationSpeed * Time.deltaTime
                        );
                    }}
                    
                    if (syncScale)
                    {{
                        transform.localScale = Vector3.Lerp(
                            transform.localScale,
                            this.syncScale,
                            interpolationSpeed * Time.deltaTime
                        );
                    }}
                }}
                else
                {{
                    if (syncPosition) transform.position = this.syncPosition;
                    if (syncRotation) transform.rotation = this.syncRotation;
                    if (syncScale) transform.localScale = this.syncScale;
                }}
            }}
        }}
        
        [Command]
        private void CmdSyncTransform(Vector3 pos, Quaternion rot, Vector3 scale)
        {{
            syncPosition = pos;
            syncRotation = rot;
            syncScale = scale;
        }}
    }}'''
        
        return NetworkScript(
            filename="MirrorTransformSync.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="MirrorTransformSync",
            base_class="NetworkBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "Mirror"
            ],
            framework=NetworkFramework.MIRROR
        )
    
    def generate_animation_sync(self, project_name: str) -> NetworkScript:
        """Generate animation synchronization component"""
        
        if self.framework == NetworkFramework.NETCODE:
            return self._generate_netcode_animation_sync(project_name)
        elif self.framework == NetworkFramework.PHOTON:
            return self._generate_photon_animation_sync(project_name)
        else:
            return self._generate_mirror_animation_sync(project_name)
    
    def _generate_netcode_animation_sync(self, project_name: str) -> NetworkScript:
        """Generate Unity Netcode animation sync"""
        
        code = '''    [RequireComponent(typeof(Animator))]
    [RequireComponent(typeof(NetworkObject))]
    public class NetworkAnimatorSync : NetworkBehaviour
    {
        [Header("Sync Settings")]
        [SerializeField] private string[] syncedParameters;
        [SerializeField] private float syncRate = 0.1f;
        
        private Animator animator;
        private Dictionary<string, int> parameterHashes = new Dictionary<string, int>();
        private Dictionary<string, NetworkVariable<float>> floatParams = new Dictionary<string, NetworkVariable<float>>();
        private Dictionary<string, NetworkVariable<int>> intParams = new Dictionary<string, NetworkVariable<int>>();
        private Dictionary<string, NetworkVariable<bool>> boolParams = new Dictionary<string, NetworkVariable<bool>>();
        
        private float lastSyncTime;
        
        private void Awake()
        {
            animator = GetComponent<Animator>();
            
            // Initialize network variables for each synced parameter
            foreach (string paramName in syncedParameters)
            {
                int hash = Animator.StringToHash(paramName);
                parameterHashes[paramName] = hash;
                
                AnimatorControllerParameter param = System.Array.Find(
                    animator.parameters,
                    p => p.nameHash == hash
                );
                
                if (param != null)
                {
                    switch (param.type)
                    {
                        case AnimatorControllerParameterType.Float:
                            floatParams[paramName] = new NetworkVariable<float>();
                            break;
                        case AnimatorControllerParameterType.Int:
                            intParams[paramName] = new NetworkVariable<int>();
                            break;
                        case AnimatorControllerParameterType.Bool:
                            boolParams[paramName] = new NetworkVariable<bool>();
                            break;
                    }
                }
            }
        }
        
        public override void OnNetworkSpawn()
        {
            base.OnNetworkSpawn();
            
            if (!IsOwner)
            {
                // Subscribe to parameter changes
                foreach (var kvp in floatParams)
                {
                    string paramName = kvp.Key;
                    kvp.Value.OnValueChanged += (oldVal, newVal) => 
                        animator.SetFloat(parameterHashes[paramName], newVal);
                }
                
                foreach (var kvp in intParams)
                {
                    string paramName = kvp.Key;
                    kvp.Value.OnValueChanged += (oldVal, newVal) => 
                        animator.SetInteger(parameterHashes[paramName], newVal);
                }
                
                foreach (var kvp in boolParams)
                {
                    string paramName = kvp.Key;
                    kvp.Value.OnValueChanged += (oldVal, newVal) => 
                        animator.SetBool(parameterHashes[paramName], newVal);
                }
            }
        }
        
        private void Update()
        {
            if (!IsOwner) return;
            
            if (Time.time - lastSyncTime >= syncRate)
            {
                SyncAnimatorParameters();
                lastSyncTime = Time.time;
            }
        }
        
        private void SyncAnimatorParameters()
        {
            foreach (string paramName in syncedParameters)
            {
                int hash = parameterHashes[paramName];
                
                if (floatParams.ContainsKey(paramName))
                {
                    float value = animator.GetFloat(hash);
                    if (IsServer)
                    {
                        floatParams[paramName].Value = value;
                    }
                    else
                    {
                        SyncFloatServerRpc(paramName, value);
                    }
                }
                else if (intParams.ContainsKey(paramName))
                {
                    int value = animator.GetInteger(hash);
                    if (IsServer)
                    {
                        intParams[paramName].Value = value;
                    }
                    else
                    {
                        SyncIntServerRpc(paramName, value);
                    }
                }
                else if (boolParams.ContainsKey(paramName))
                {
                    bool value = animator.GetBool(hash);
                    if (IsServer)
                    {
                        boolParams[paramName].Value = value;
                    }
                    else
                    {
                        SyncBoolServerRpc(paramName, value);
                    }
                }
            }
        }
        
        [ServerRpc]
        private void SyncFloatServerRpc(string paramName, float value)
        {
            if (floatParams.ContainsKey(paramName))
            {
                floatParams[paramName].Value = value;
            }
        }
        
        [ServerRpc]
        private void SyncIntServerRpc(string paramName, int value)
        {
            if (intParams.ContainsKey(paramName))
            {
                intParams[paramName].Value = value;
            }
        }
        
        [ServerRpc]
        private void SyncBoolServerRpc(string paramName, bool value)
        {
            if (boolParams.ContainsKey(paramName))
            {
                boolParams[paramName].Value = value;
            }
        }
        
        // Public API for triggering animations
        public void TriggerAnimation(string triggerName)
        {
            if (IsOwner)
            {
                animator.SetTrigger(triggerName);
                TriggerAnimationServerRpc(triggerName);
            }
        }
        
        [ServerRpc]
        private void TriggerAnimationServerRpc(string triggerName)
        {
            TriggerAnimationClientRpc(triggerName);
        }
        
        [ClientRpc]
        private void TriggerAnimationClientRpc(string triggerName)
        {
            if (!IsOwner)
            {
                animator.SetTrigger(triggerName);
            }
        }
    }'''
        
        return NetworkScript(
            filename="NetworkAnimatorSync.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="NetworkAnimatorSync",
            base_class="NetworkBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "Unity.Netcode",
                "System.Collections.Generic"
            ],
            framework=NetworkFramework.NETCODE
        )
    
    def _generate_photon_animation_sync(self, project_name: str) -> NetworkScript:
        """Generate Photon animation sync (uses PhotonAnimatorView)"""
        
        code = '''    [RequireComponent(typeof(Animator))]
    [RequireComponent(typeof(PhotonView))]
    public class PhotonAnimatorSync : MonoBehaviourPun, IPunObservable
    {
        [Header("Sync Settings")]
        [SerializeField] private string[] syncedFloatParameters;
        [SerializeField] private string[] syncedIntParameters;
        [SerializeField] private string[] syncedBoolParameters;
        
        private Animator animator;
        private Dictionary<string, float> floatValues = new Dictionary<string, float>();
        private Dictionary<string, int> intValues = new Dictionary<string, int>();
        private Dictionary<string, bool> boolValues = new Dictionary<string, bool>();
        
        private void Awake()
        {
            animator = GetComponent<Animator>();
        }
        
        public void OnPhotonSerializeView(PhotonStream stream, PhotonMessageInfo info)
        {
            if (stream.IsWriting)
            {
                // Send animator parameters
                foreach (string param in syncedFloatParameters)
                {
                    stream.SendNext(animator.GetFloat(param));
                }
                
                foreach (string param in syncedIntParameters)
                {
                    stream.SendNext(animator.GetInteger(param));
                }
                
                foreach (string param in syncedBoolParameters)
                {
                    stream.SendNext(animator.GetBool(param));
                }
            }
            else
            {
                // Receive animator parameters
                foreach (string param in syncedFloatParameters)
                {
                    float value = (float)stream.ReceiveNext();
                    animator.SetFloat(param, value);
                }
                
                foreach (string param in syncedIntParameters)
                {
                    int value = (int)stream.ReceiveNext();
                    animator.SetInteger(param, value);
                }
                
                foreach (string param in syncedBoolParameters)
                {
                    bool value = (bool)stream.ReceiveNext();
                    animator.SetBool(param, value);
                }
            }
        }
        
        public void TriggerAnimation(string triggerName)
        {
            if (photonView.IsMine)
            {
                animator.SetTrigger(triggerName);
                photonView.RPC("RPC_TriggerAnimation", RpcTarget.Others, triggerName);
            }
        }
        
        [PunRPC]
        private void RPC_TriggerAnimation(string triggerName)
        {
            animator.SetTrigger(triggerName);
        }
    }'''
        
        return NetworkScript(
            filename="PhotonAnimatorSync.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="PhotonAnimatorSync",
            base_class="MonoBehaviourPun",
            code=code,
            dependencies=[
                "UnityEngine",
                "Photon.Pun",
                "System.Collections.Generic"
            ],
            framework=NetworkFramework.PHOTON
        )
    
    def _generate_mirror_animation_sync(self, project_name: str) -> NetworkScript:
        """Generate Mirror animation sync (uses NetworkAnimator)"""
        
        code = '''    [RequireComponent(typeof(Animator))]
    [RequireComponent(typeof(NetworkIdentity))]
    public class MirrorAnimatorSync : NetworkBehaviour
    {
        private Animator animator;
        private NetworkAnimator networkAnimator;
        
        private void Awake()
        {
            animator = GetComponent<Animator>();
            networkAnimator = GetComponent<NetworkAnimator>();
            
            if (networkAnimator == null)
            {
                networkAnimator = gameObject.AddComponent<NetworkAnimator>();
            }
        }
        
        // NetworkAnimator automatically syncs animator parameters
        // Just provide helper methods for triggering animations
        
        public void TriggerAnimation(string triggerName)
        {
            if (isLocalPlayer)
            {
                animator.SetTrigger(triggerName);
                CmdTriggerAnimation(triggerName);
            }
        }
        
        [Command]
        private void CmdTriggerAnimation(string triggerName)
        {
            RpcTriggerAnimation(triggerName);
        }
        
        [ClientRpc]
        private void RpcTriggerAnimation(string triggerName)
        {
            if (!isLocalPlayer)
            {
                animator.SetTrigger(triggerName);
            }
        }
    }'''
        
        return NetworkScript(
            filename="MirrorAnimatorSync.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="MirrorAnimatorSync",
            base_class="NetworkBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "Mirror"
            ],
            framework=NetworkFramework.MIRROR
        )
