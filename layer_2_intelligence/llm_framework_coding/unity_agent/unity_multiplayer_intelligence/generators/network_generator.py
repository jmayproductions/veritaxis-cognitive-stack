"""
Network Code Generator for Unity Multiplayer

Generates Unity networking scripts for different frameworks:
- Unity Netcode for GameObjects
- Photon PUN2
- Mirror Networking
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum


class NetworkFramework(Enum):
    """Supported networking frameworks"""
    NETCODE = "netcode"  # Unity Netcode for GameObjects
    PHOTON = "photon"    # Photon PUN2
    MIRROR = "mirror"    # Mirror Networking


@dataclass
class NetworkScript:
    """Represents a Unity networking script"""
    filename: str
    namespace: str
    class_name: str
    base_class: str  # "NetworkBehaviour", "MonoBehaviourPunCallbacks", etc.
    code: str
    dependencies: List[str]
    framework: NetworkFramework
    
    def get_full_code(self) -> str:
        """Get complete C# code with using statements"""
        using_statements = "\n".join(f"using {dep};" for dep in self.dependencies)
        return f"{using_statements}\n\nnamespace {self.namespace}\n{{\n{self.code}\n}}"


class NetworkGenerator:
    """Generates Unity multiplayer networking code"""
    
    def __init__(self, framework: NetworkFramework = NetworkFramework.NETCODE):
        self.framework = framework
    
    def generate_network_player(self, project_name: str, mechanics: List[str],
                                has_combat: bool = False) -> NetworkScript:
        """
        Generate networked player controller
        
        Args:
            project_name: Name of the project
            mechanics: List of player mechanics
            has_combat: Whether player has combat capabilities
            
        Returns:
            NetworkScript with player networking code
        """
        
        if self.framework == NetworkFramework.NETCODE:
            return self._generate_netcode_player(project_name, mechanics, has_combat)
        elif self.framework == NetworkFramework.PHOTON:
            return self._generate_photon_player(project_name, mechanics, has_combat)
        else:  # MIRROR
            return self._generate_mirror_player(project_name, mechanics, has_combat)
    
    def _generate_netcode_player(self, project_name: str, mechanics: List[str],
                                 has_combat: bool) -> NetworkScript:
        """Generate Unity Netcode for GameObjects player"""
        
        has_jump = "jump" in mechanics
        has_dash = "dash" in mechanics
        
        code = f'''    [RequireComponent(typeof(NetworkObject))]
    [RequireComponent(typeof(Rigidbody2D))]
    public class NetworkPlayer : NetworkBehaviour
    {{
        [Header("Movement")]
        [SerializeField] private float moveSpeed = 5f;
        [SerializeField] private float acceleration = 10f;
        
        [Header("Network")]
        [SerializeField] private bool syncPosition = true;
        [SerializeField] private float positionSyncRate = 0.1f;
        
        // Network Variables
        private NetworkVariable<Vector2> networkPosition = new NetworkVariable<Vector2>();
        private NetworkVariable<int> networkHealth = new NetworkVariable<int>(100);
        private NetworkVariable<bool> networkIsGrounded = new NetworkVariable<bool>();
        
        // Components
        private Rigidbody2D rb;
        private SpriteRenderer spriteRenderer;
        
        // State
        private Vector2 moveInput;
        private float lastSyncTime;
        
        private void Awake()
        {{
            rb = GetComponent<Rigidbody2D>();
            spriteRenderer = GetComponent<SpriteRenderer>();
        }}
        
        public override void OnNetworkSpawn()
        {{
            base.OnNetworkSpawn();
            
            if (IsOwner)
            {{
                // This is the local player
                Camera.main.GetComponent<CameraFollow>()?.SetTarget(transform);
            }}
            else
            {{
                // This is a remote player - disable local input
                enabled = false;
            }}
            
            // Subscribe to network variable changes
            networkPosition.OnValueChanged += OnPositionChanged;
            networkHealth.OnValueChanged += OnHealthChanged;
        }}
        
        private void Update()
        {{
            if (!IsOwner) return;
            
            // Get input (only on local player)
            moveInput.x = Input.GetAxisRaw("Horizontal");
            moveInput.y = Input.GetAxisRaw("Vertical");
            
            // Handle jump
'''
        
        if has_jump:
            code += '''            if (Input.GetKeyDown(KeyCode.Space) && networkIsGrounded.Value)
            {{
                JumpServerRpc();
            }}
            
'''
        
        if has_dash:
            code += '''            // Handle dash
            if (Input.GetKeyDown(KeyCode.LeftShift))
            {{
                DashServerRpc();
            }}
            
'''
        
        if has_combat:
            code += '''            // Handle attack
            if (Input.GetMouseButtonDown(0))
            {{
                AttackServerRpc();
            }}
            
'''
        
        code += '''            // Sync position periodically
            if (Time.time - lastSyncTime > positionSyncRate)
            {{
                SyncPositionServerRpc(transform.position);
                lastSyncTime = Time.time;
            }}
        }}
        
        private void FixedUpdate()
        {{
            if (!IsOwner) return;
            
            // Apply movement
            Vector2 targetVelocity = moveInput.normalized * moveSpeed;
            rb.velocity = Vector2.Lerp(rb.velocity, targetVelocity, acceleration * Time.fixedDeltaTime);
            
            // Update grounded state
            bool wasGrounded = networkIsGrounded.Value;
            bool isGrounded = Physics2D.Raycast(transform.position, Vector2.down, 0.6f, LayerMask.GetMask("Ground"));
            
            if (isGrounded != wasGrounded)
            {{
                UpdateGroundedServerRpc(isGrounded);
            }}
        }}
        
        // Server RPCs (Client → Server)
        [ServerRpc]
        private void SyncPositionServerRpc(Vector2 position)
        {{
            networkPosition.Value = position;
        }}
        
        [ServerRpc]
        private void UpdateGroundedServerRpc(bool grounded)
        {{
            networkIsGrounded.Value = grounded;
        }}
'''
        
        if has_jump:
            code += '''        
        [ServerRpc]
        private void JumpServerRpc()
        {{
            // Validate jump on server
            if (networkIsGrounded.Value)
            {{
                rb.AddForce(Vector2.up * 12f, ForceMode2D.Impulse);
                JumpClientRpc();
            }}
        }}
        
        [ClientRpc]
        private void JumpClientRpc()
        {{
            // Play jump animation/sound on all clients
            Debug.Log($"Player {{OwnerClientId}} jumped!");
        }}
'''
        
        if has_dash:
            code += '''        
        [ServerRpc]
        private void DashServerRpc()
        {{
            Vector2 dashDir = moveInput.normalized;
            if (dashDir == Vector2.zero) dashDir = Vector2.right;
            
            rb.AddForce(dashDir * 15f, ForceMode2D.Impulse);
            DashClientRpc();
        }}
        
        [ClientRpc]
        private void DashClientRpc()
        {{
            // Visual feedback for dash
            Debug.Log($"Player {{OwnerClientId}} dashed!");
        }}
'''
        
        if has_combat:
            code += '''        
        [ServerRpc]
        private void AttackServerRpc()
        {{
            // Check for hits on server (authoritative)
            Collider2D[] hits = Physics2D.OverlapCircleAll(
                transform.position + Vector3.right * 0.5f, 
                1f, 
                LayerMask.GetMask("Player", "Enemy")
            );
            
            foreach (var hit in hits)
            {{
                if (hit.gameObject == gameObject) continue;
                
                var targetPlayer = hit.GetComponent<NetworkPlayer>();
                if (targetPlayer != null)
                {{
                    targetPlayer.TakeDamageServerRpc(25);
                }}
            }}
            
            AttackClientRpc();
        }}
        
        [ClientRpc]
        private void AttackClientRpc()
        {{
            // Play attack animation on all clients
            Debug.Log($"Player {{OwnerClientId}} attacked!");
        }}
        
        [ServerRpc(RequireOwnership = false)]
        public void TakeDamageServerRpc(int damage)
        {{
            int newHealth = Mathf.Max(0, networkHealth.Value - damage);
            networkHealth.Value = newHealth;
            
            if (newHealth <= 0)
            {{
                DieServerRpc();
            }}
        }}
        
        [ServerRpc]
        private void DieServerRpc()
        {{
            DieClientRpc();
        }}
        
        [ClientRpc]
        private void DieClientRpc()
        {{
            Debug.Log($"Player {{OwnerClientId}} died!");
            
            if (IsOwner)
            {{
                // Respawn logic
                StartCoroutine(RespawnCoroutine());
            }}
        }}
        
        private System.Collections.IEnumerator RespawnCoroutine()
        {{
            yield return new WaitForSeconds(3f);
            
            if (IsServer)
            {{
                networkHealth.Value = 100;
                transform.position = Vector3.zero; // Respawn point
            }}
        }}
'''
        
        code += '''        
        // Callback for network variable changes
        private void OnPositionChanged(Vector2 oldPos, Vector2 newPos)
        {{
            if (!IsOwner)
            {{
                // Interpolate to new position for smooth movement
                transform.position = Vector2.Lerp(transform.position, newPos, 0.5f);
            }}
        }}
        
        private void OnHealthChanged(int oldHealth, int newHealth)
        {{
            Debug.Log($"Player {{OwnerClientId}} health: {{newHealth}}/100");
            // Update UI health bar
        }}
        
        private void OnDrawGizmosSelected()
        {{
            // Draw attack range
            Gizmos.color = Color.red;
            Gizmos.DrawWireSphere(transform.position + Vector3.right * 0.5f, 1f);
        }}
    }}'''
        
        return NetworkScript(
            filename="NetworkPlayer.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="NetworkPlayer",
            base_class="NetworkBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "Unity.Netcode",
                "System.Collections"
            ],
            framework=NetworkFramework.NETCODE
        )
    
    def _generate_photon_player(self, project_name: str, mechanics: List[str],
                                has_combat: bool) -> NetworkScript:
        """Generate Photon PUN2 player"""
        
        code = f'''    [RequireComponent(typeof(PhotonView))]
    [RequireComponent(typeof(Rigidbody2D))]
    public class PhotonPlayer : MonoBehaviourPunCallbacks, IPunObservable
    {{
        [Header("Movement")]
        [SerializeField] private float moveSpeed = 5f;
        
        [Header("Network")]
        [SerializeField] private bool syncPosition = true;
        
        // Photon View
        private PhotonView photonView;
        
        // Components
        private Rigidbody2D rb;
        private SpriteRenderer spriteRenderer;
        
        // Network sync
        private Vector2 networkPosition;
        private Quaternion networkRotation;
        private int networkHealth = 100;
        
        private void Awake()
        {{
            photonView = GetComponent<PhotonView>();
            rb = GetComponent<Rigidbody2D>();
            spriteRenderer = GetComponent<SpriteRenderer>();
        }}
        
        private void Start()
        {{
            if (photonView.IsMine)
            {{
                // This is the local player
                Camera.main.GetComponent<CameraFollow>()?.SetTarget(transform);
            }}
            else
            {{
                // Remote player - different color
                spriteRenderer.color = new Color(0.5f, 0.5f, 1f);
            }}
        }}
        
        private void Update()
        {{
            if (!photonView.IsMine) return;
            
            // Get input
            float horizontal = Input.GetAxisRaw("Horizontal");
            float vertical = Input.GetAxisRaw("Vertical");
            Vector2 moveInput = new Vector2(horizontal, vertical).normalized;
            
            rb.velocity = moveInput * moveSpeed;
            
            // Handle jump
            if (Input.GetKeyDown(KeyCode.Space))
            {{
                photonView.RPC("RPC_Jump", RpcTarget.AllBuffered);
            }}
            
            // Handle attack
            if (Input.GetMouseButtonDown(0))
            {{
                photonView.RPC("RPC_Attack", RpcTarget.AllBuffered, PhotonNetwork.Time);
            }}
        }}
        
        private void FixedUpdate()
        {{
            if (!photonView.IsMine && syncPosition)
            {{
                // Interpolate remote players
                transform.position = Vector2.Lerp(transform.position, networkPosition, 0.1f);
                transform.rotation = Quaternion.Lerp(transform.rotation, networkRotation, 0.1f);
            }}
        }}
        
        // IPunObservable - sync data across network
        public void OnPhotonSerializeView(PhotonStream stream, PhotonMessageInfo info)
        {{
            if (stream.IsWriting)
            {{
                // Send data to other players
                stream.SendNext(transform.position);
                stream.SendNext(transform.rotation);
                stream.SendNext(networkHealth);
            }}
            else
            {{
                // Receive data from other players
                networkPosition = (Vector2)stream.ReceiveNext();
                networkRotation = (Quaternion)stream.ReceiveNext();
                networkHealth = (int)stream.ReceiveNext();
            }}
        }}
        
        [PunRPC]
        private void RPC_Jump()
        {{
            Debug.Log($"Player {{photonView.Owner.NickName}} jumped!");
            rb.AddForce(Vector2.up * 12f, ForceMode2D.Impulse);
        }}
        
        [PunRPC]
        private void RPC_Attack(double timestamp)
        {{
            Debug.Log($"Player {{photonView.Owner.NickName}} attacked!");
            
            // Only server validates hits
            if (PhotonNetwork.IsMasterClient)
            {{
                Collider2D[] hits = Physics2D.OverlapCircleAll(transform.position, 1f);
                foreach (var hit in hits)
                {{
                    var player = hit.GetComponent<PhotonPlayer>();
                    if (player != null && player != this)
                    {{
                        player.photonView.RPC("RPC_TakeDamage", RpcTarget.AllBuffered, 25);
                    }}
                }}
            }}
        }}
        
        [PunRPC]
        private void RPC_TakeDamage(int damage)
        {{
            networkHealth = Mathf.Max(0, networkHealth - damage);
            
            Debug.Log($"Player {{photonView.Owner.NickName}} took {{damage}} damage. Health: {{networkHealth}}");
            
            if (networkHealth <= 0 && photonView.IsMine)
            {{
                photonView.RPC("RPC_Die", RpcTarget.AllBuffered);
            }}
        }}
        
        [PunRPC]
        private void RPC_Die()
        {{
            Debug.Log($"Player {{photonView.Owner.NickName}} died!");
            
            if (photonView.IsMine)
            {{
                StartCoroutine(RespawnCoroutine());
            }}
        }}
        
        private System.Collections.IEnumerator RespawnCoroutine()
        {{
            yield return new WaitForSeconds(3f);
            networkHealth = 100;
            transform.position = Vector3.zero;
        }}
    }}'''
        
        return NetworkScript(
            filename="PhotonPlayer.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="PhotonPlayer",
            base_class="MonoBehaviourPunCallbacks",
            code=code,
            dependencies=[
                "UnityEngine",
                "Photon.Pun",
                "Photon.Realtime",
                "System.Collections"
            ],
            framework=NetworkFramework.PHOTON
        )
    
    def _generate_mirror_player(self, project_name: str, mechanics: List[str],
                                has_combat: bool) -> NetworkScript:
        """Generate Mirror Networking player"""
        
        code = f'''    [RequireComponent(typeof(NetworkIdentity))]
    [RequireComponent(typeof(Rigidbody2D))]
    public class MirrorPlayer : NetworkBehaviour
    {{
        [Header("Movement")]
        [SerializeField] private float moveSpeed = 5f;
        
        [Header("Network")]
        [SyncVar] private Vector2 syncPosition;
        [SyncVar] private int syncHealth = 100;
        [SyncVar(hook = nameof(OnColorChanged))] private Color syncColor = Color.white;
        
        // Components
        private Rigidbody2D rb;
        private SpriteRenderer spriteRenderer;
        
        private void Awake()
        {{
            rb = GetComponent<Rigidbody2D>();
            spriteRenderer = GetComponent<SpriteRenderer>();
        }}
        
        public override void OnStartLocalPlayer()
        {{
            // Local player specific setup
            Camera.main.GetComponent<CameraFollow>()?.SetTarget(transform);
            CmdSetColor(Random.ColorHSV());
        }}
        
        private void Update()
        {{
            if (!isLocalPlayer) return;
            
            // Get input
            float horizontal = Input.GetAxisRaw("Horizontal");
            float vertical = Input.GetAxisRaw("Vertical");
            Vector2 moveInput = new Vector2(horizontal, vertical).normalized;
            
            rb.velocity = moveInput * moveSpeed;
            
            // Sync position
            if (isServer)
            {{
                syncPosition = transform.position;
            }}
            else if (Vector2.Distance(transform.position, syncPosition) > 0.5f)
            {{
                transform.position = syncPosition;
            }}
            
            // Handle jump
            if (Input.GetKeyDown(KeyCode.Space))
            {{
                CmdJump();
            }}
            
            // Handle attack
            if (Input.GetMouseButtonDown(0))
            {{
                CmdAttack();
            }}
        }}
        
        // Commands (Client → Server)
        [Command]
        private void CmdSetColor(Color color)
        {{
            syncColor = color;
        }}
        
        [Command]
        private void CmdJump()
        {{
            rb.AddForce(Vector2.up * 12f, ForceMode2D.Impulse);
            RpcJump();
        }}
        
        [Command]
        private void CmdAttack()
        {{
            // Server validates hit
            Collider2D[] hits = Physics2D.OverlapCircleAll(transform.position, 1f);
            foreach (var hit in hits)
            {{
                var player = hit.GetComponent<MirrorPlayer>();
                if (player != null && player != this)
                {{
                    player.TakeDamage(25);
                }}
            }}
            
            RpcAttack();
        }}
        
        // ClientRpcs (Server → All Clients)
        [ClientRpc]
        private void RpcJump()
        {{
            Debug.Log("Player jumped!");
        }}
        
        [ClientRpc]
        private void RpcAttack()
        {{
            Debug.Log("Player attacked!");
        }}
        
        [Server]
        public void TakeDamage(int damage)
        {{
            syncHealth = Mathf.Max(0, syncHealth - damage);
            
            if (syncHealth <= 0)
            {{
                RpcDie();
            }}
        }}
        
        [ClientRpc]
        private void RpcDie()
        {{
            Debug.Log("Player died!");
            
            if (isLocalPlayer)
            {{
                StartCoroutine(RespawnCoroutine());
            }}
        }}
        
        private System.Collections.IEnumerator RespawnCoroutine()
        {{
            yield return new WaitForSeconds(3f);
            
            if (isServer)
            {{
                syncHealth = 100;
                transform.position = Vector3.zero;
            }}
        }}
        
        // SyncVar hook
        private void OnColorChanged(Color oldColor, Color newColor)
        {{
            spriteRenderer.color = newColor;
        }}
    }}'''
        
        return NetworkScript(
            filename="MirrorPlayer.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="MirrorPlayer",
            base_class="NetworkBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "Mirror",
                "System.Collections"
            ],
            framework=NetworkFramework.MIRROR
        )
    
    def generate_network_manager(self, project_name: str, max_players: int = 4) -> NetworkScript:
        """Generate network manager for handling connections"""
        
        if self.framework == NetworkFramework.NETCODE:
            return self._generate_netcode_manager(project_name, max_players)
        elif self.framework == NetworkFramework.PHOTON:
            return self._generate_photon_manager(project_name, max_players)
        else:
            return self._generate_mirror_manager(project_name, max_players)
    
    def _generate_netcode_manager(self, project_name: str, max_players: int) -> NetworkScript:
        """Generate Unity Netcode network manager"""
        
        code = f'''    public class GameNetworkManager : MonoBehaviour
    {{
        [Header("Network Settings")]
        [SerializeField] private int maxPlayers = {max_players};
        [SerializeField] private GameObject playerPrefab;
        
        [Header("Spawn Settings")]
        [SerializeField] private Transform[] spawnPoints;
        
        private NetworkManager networkManager;
        
        private void Awake()
        {{
            networkManager = GetComponent<NetworkManager>();
            
            // Subscribe to connection events
            networkManager.OnClientConnectedCallback += OnClientConnected;
            networkManager.OnClientDisconnectCallback += OnClientDisconnected;
        }}
        
        private void OnDestroy()
        {{
            if (networkManager != null)
            {{
                networkManager.OnClientConnectedCallback -= OnClientConnected;
                networkManager.OnClientDisconnectCallback -= OnClientDisconnected;
            }}
        }}
        
        public void StartHost()
        {{
            networkManager.StartHost();
            Debug.Log("Started as Host");
        }}
        
        public void StartClient()
        {{
            networkManager.StartClient();
            Debug.Log("Started as Client");
        }}
        
        public void StartServer()
        {{
            networkManager.StartServer();
            Debug.Log("Started as Server");
        }}
        
        public void Shutdown()
        {{
            networkManager.Shutdown();
            Debug.Log("Network shutdown");
        }}
        
        private void OnClientConnected(ulong clientId)
        {{
            Debug.Log($"Client {{clientId}} connected");
            
            if (NetworkManager.Singleton.IsServer)
            {{
                // Spawn player for connected client
                SpawnPlayerForClient(clientId);
            }}
        }}
        
        private void OnClientDisconnected(ulong clientId)
        {{
            Debug.Log($"Client {{clientId}} disconnected");
        }}
        
        private void SpawnPlayerForClient(ulong clientId)
        {{
            if (playerPrefab == null)
            {{
                Debug.LogError("Player prefab not assigned!");
                return;
            }}
            
            // Get spawn point
            Vector3 spawnPos = Vector3.zero;
            if (spawnPoints != null && spawnPoints.Length > 0)
            {{
                int spawnIndex = (int)(clientId % (ulong)spawnPoints.Length);
                spawnPos = spawnPoints[spawnIndex].position;
            }}
            
            // Spawn player
            GameObject playerObj = Instantiate(playerPrefab, spawnPos, Quaternion.identity);
            NetworkObject netObj = playerObj.GetComponent<NetworkObject>();
            
            if (netObj != null)
            {{
                netObj.SpawnAsPlayerObject(clientId);
            }}
        }}
        
        public int GetConnectedPlayersCount()
        {{
            return NetworkManager.Singleton.ConnectedClients.Count;
        }}
        
        public bool IsServerFull()
        {{
            return GetConnectedPlayersCount() >= maxPlayers;
        }}
    }}'''
        
        return NetworkScript(
            filename="GameNetworkManager.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="GameNetworkManager",
            base_class="MonoBehaviour",
            code=code,
            dependencies=["UnityEngine", "Unity.Netcode"],
            framework=NetworkFramework.NETCODE
        )
    
    def _generate_photon_manager(self, project_name: str, max_players: int) -> NetworkScript:
        """Generate Photon PUN2 network manager"""
        
        code = f'''    public class PhotonGameManager : MonoBehaviourPunCallbacks
    {{
        [Header("Network Settings")]
        [SerializeField] private int maxPlayers = {max_players};
        [SerializeField] private GameObject playerPrefab;
        
        [Header("Spawn Settings")]
        [SerializeField] private Transform[] spawnPoints;
        
        private void Start()
        {{
            // Connect to Photon
            if (!PhotonNetwork.IsConnected)
            {{
                PhotonNetwork.ConnectUsingSettings();
            }}
        }}
        
        public override void OnConnectedToMaster()
        {{
            Debug.Log("Connected to Photon Master Server");
            PhotonNetwork.JoinLobby();
        }}
        
        public override void OnJoinedLobby()
        {{
            Debug.Log("Joined Photon Lobby");
        }}
        
        public void CreateRoom(string roomName)
        {{
            RoomOptions options = new RoomOptions();
            options.MaxPlayers = (byte)maxPlayers;
            options.IsVisible = true;
            options.IsOpen = true;
            
            PhotonNetwork.CreateRoom(roomName, options);
        }}
        
        public void JoinRoom(string roomName)
        {{
            PhotonNetwork.JoinRoom(roomName);
        }}
        
        public void JoinRandomRoom()
        {{
            PhotonNetwork.JoinRandomRoom();
        }}
        
        public override void OnJoinedRoom()
        {{
            Debug.Log($"Joined room: {{PhotonNetwork.CurrentRoom.Name}}");
            SpawnPlayer();
        }}
        
        public override void OnJoinRoomFailed(short returnCode, string message)
        {{
            Debug.LogError($"Failed to join room: {{message}}");
        }}
        
        public override void OnCreatedRoom()
        {{
            Debug.Log($"Created room: {{PhotonNetwork.CurrentRoom.Name}}");
        }}
        
        public override void OnCreateRoomFailed(short returnCode, string message)
        {{
            Debug.LogError($"Failed to create room: {{message}}");
        }}
        
        public override void OnPlayerEnteredRoom(Player newPlayer)
        {{
            Debug.Log($"Player {{newPlayer.NickName}} joined");
        }}
        
        public override void OnPlayerLeftRoom(Player otherPlayer)
        {{
            Debug.Log($"Player {{otherPlayer.NickName}} left");
        }}
        
        private void SpawnPlayer()
        {{
            if (playerPrefab == null)
            {{
                Debug.LogError("Player prefab not assigned!");
                return;
            }}
            
            // Get spawn point
            Vector3 spawnPos = Vector3.zero;
            if (spawnPoints != null && spawnPoints.Length > 0)
            {{
                int spawnIndex = PhotonNetwork.LocalPlayer.ActorNumber % spawnPoints.Length;
                spawnPos = spawnPoints[spawnIndex].position;
            }}
            
            // Spawn player over network
            PhotonNetwork.Instantiate(playerPrefab.name, spawnPos, Quaternion.identity);
        }}
        
        public void LeaveRoom()
        {{
            PhotonNetwork.LeaveRoom();
        }}
        
        public override void OnLeftRoom()
        {{
            Debug.Log("Left room");
        }}
        
        public int GetPlayerCount()
        {{
            return PhotonNetwork.CurrentRoom != null ? PhotonNetwork.CurrentRoom.PlayerCount : 0;
        }}
        
        public bool IsRoomFull()
        {{
            return PhotonNetwork.CurrentRoom != null && 
                   PhotonNetwork.CurrentRoom.PlayerCount >= PhotonNetwork.CurrentRoom.MaxPlayers;
        }}
    }}'''
        
        return NetworkScript(
            filename="PhotonGameManager.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="PhotonGameManager",
            base_class="MonoBehaviourPunCallbacks",
            code=code,
            dependencies=["UnityEngine", "Photon.Pun", "Photon.Realtime"],
            framework=NetworkFramework.PHOTON
        )
    
    def _generate_mirror_manager(self, project_name: str, max_players: int) -> NetworkScript:
        """Generate Mirror network manager (extends Mirror's NetworkManager)"""
        
        code = f'''    public class MirrorGameManager : NetworkManager
    {{
        [Header("Spawn Settings")]
        [SerializeField] private Transform[] spawnPoints;
        
        private int nextSpawnPoint = 0;
        
        public override void OnStartServer()
        {{
            base.OnStartServer();
            Debug.Log("Server started");
        }}
        
        public override void OnStartClient()
        {{
            base.OnStartClient();
            Debug.Log("Client started");
        }}
        
        public override void OnServerConnect(NetworkConnectionToClient conn)
        {{
            base.OnServerConnect(conn);
            Debug.Log($"Client {{conn.connectionId}} connected");
            
            if (numPlayers >= maxConnections)
            {{
                conn.Disconnect();
                return;
            }}
        }}
        
        public override void OnServerDisconnect(NetworkConnectionToClient conn)
        {{
            base.OnServerDisconnect(conn);
            Debug.Log($"Client {{conn.connectionId}} disconnected");
        }}
        
        public override void OnServerAddPlayer(NetworkConnectionToClient conn)
        {{
            // Get spawn point
            Vector3 spawnPos = Vector3.zero;
            if (spawnPoints != null && spawnPoints.Length > 0)
            {{
                spawnPos = spawnPoints[nextSpawnPoint].position;
                nextSpawnPoint = (nextSpawnPoint + 1) % spawnPoints.Length;
            }}
            
            // Spawn player
            GameObject player = Instantiate(playerPrefab, spawnPos, Quaternion.identity);
            NetworkServer.AddPlayerForConnection(conn, player);
        }}
        
        public int GetConnectedPlayersCount()
        {{
            return NetworkServer.connections.Count;
        }}
        
        public bool IsServerFull()
        {{
            return numPlayers >= maxConnections;
        }}
    }}'''
        
        return NetworkScript(
            filename="MirrorGameManager.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="MirrorGameManager",
            base_class="NetworkManager",
            code=code,
            dependencies=["UnityEngine", "Mirror"],
            framework=NetworkFramework.MIRROR
        )
