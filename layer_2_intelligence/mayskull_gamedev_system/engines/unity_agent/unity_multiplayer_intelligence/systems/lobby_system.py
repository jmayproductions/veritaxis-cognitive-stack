"""
Lobby System for Unity Multiplayer

Handles lobby creation, room management, player ready states, and matchmaking
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum

from ..generators.network_generator import NetworkFramework, NetworkScript


@dataclass
class LobbyConfig:
    """Configuration for lobby system"""
    max_players: int = 4
    min_players: int = 2
    lobby_name: str = "Game Lobby"
    allow_spectators: bool = False
    auto_start_when_full: bool = False


class LobbySystem:
    """Generates Unity lobby and matchmaking systems"""
    
    def __init__(self, framework: NetworkFramework = NetworkFramework.NETCODE):
        self.framework = framework
    
    def generate_lobby_manager(self, project_name: str, config: LobbyConfig) -> NetworkScript:
        """
        Generate lobby manager script
        
        Args:
            project_name: Name of the project
            config: Lobby configuration
            
        Returns:
            NetworkScript with lobby management code
        """
        
        if self.framework == NetworkFramework.NETCODE:
            return self._generate_netcode_lobby(project_name, config)
        elif self.framework == NetworkFramework.PHOTON:
            return self._generate_photon_lobby(project_name, config)
        else:
            return self._generate_mirror_lobby(project_name, config)
    
    def _generate_netcode_lobby(self, project_name: str, config: LobbyConfig) -> NetworkScript:
        """Generate Unity Netcode lobby system"""
        
        code = f'''    public class LobbyManager : NetworkBehaviour
    {{
        [Header("Lobby Settings")]
        [SerializeField] private int maxPlayers = {config.max_players};
        [SerializeField] private int minPlayers = {config.min_players};
        [SerializeField] private bool autoStartWhenFull = {str(config.auto_start_when_full).lower()};
        
        [Header("UI References")]
        [SerializeField] private GameObject lobbyUI;
        [SerializeField] private Transform playerListParent;
        [SerializeField] private GameObject playerListItemPrefab;
        [SerializeField] private Button startGameButton;
        [SerializeField] private Button readyButton;
        
        [Header("Scenes")]
        [SerializeField] private string gameSceneName = "GameScene";
        
        // Network synchronized player list
        private NetworkList<LobbyPlayerData> lobbyPlayers;
        
        // Local state
        private Dictionary<ulong, GameObject> playerListItems = new Dictionary<ulong, GameObject>();
        
        private void Awake()
        {{
            lobbyPlayers = new NetworkList<LobbyPlayerData>();
            
            if (startGameButton != null)
            {{
                startGameButton.onClick.AddListener(OnStartGameClicked);
            }}
            
            if (readyButton != null)
            {{
                readyButton.onClick.AddListener(OnReadyClicked);
            }}
        }}
        
        public override void OnNetworkSpawn()
        {{
            base.OnNetworkSpawn();
            
            if (IsServer)
            {{
                // Server: Listen for player connections
                NetworkManager.Singleton.OnClientConnectedCallback += OnClientConnected;
                NetworkManager.Singleton.OnClientDisconnectCallback += OnClientDisconnected;
            }}
            
            // All clients: Listen for lobby updates
            lobbyPlayers.OnListChanged += OnLobbyPlayersChanged;
            
            // Request current lobby state from server
            if (!IsServer)
            {{
                RequestLobbyStateServerRpc();
            }}
        }}
        
        public override void OnNetworkDespawn()
        {{
            if (IsServer)
            {{
                NetworkManager.Singleton.OnClientConnectedCallback -= OnClientConnected;
                NetworkManager.Singleton.OnClientDisconnectCallback -= OnClientDisconnected;
            }}
            
            lobbyPlayers.OnListChanged -= OnLobbyPlayersChanged;
            
            base.OnNetworkDespawn();
        }}
        
        private void OnClientConnected(ulong clientId)
        {{
            if (!IsServer) return;
            
            // Add player to lobby
            var playerData = new LobbyPlayerData
            {{
                clientId = clientId,
                playerName = $"Player {{lobbyPlayers.Count + 1}}",
                isReady = false,
                isHost = clientId == NetworkManager.Singleton.LocalClientId
            }};
            
            lobbyPlayers.Add(playerData);
            
            Debug.Log($"Player {{clientId}} joined lobby");
            
            // Check if lobby is full and auto-start is enabled
            if (autoStartWhenFull && lobbyPlayers.Count >= maxPlayers)
            {{
                StartGame();
            }}
        }}
        
        private void OnClientDisconnected(ulong clientId)
        {{
            if (!IsServer) return;
            
            // Remove player from lobby
            for (int i = 0; i < lobbyPlayers.Count; i++)
            {{
                if (lobbyPlayers[i].clientId == clientId)
                {{
                    lobbyPlayers.RemoveAt(i);
                    Debug.Log($"Player {{clientId}} left lobby");
                    break;
                }}
            }}
        }}
        
        private void OnLobbyPlayersChanged(NetworkListEvent<LobbyPlayerData> changeEvent)
        {{
            // Update UI
            RefreshPlayerList();
            
            // Update start button state
            UpdateStartButtonState();
        }}
        
        private void RefreshPlayerList()
        {{
            // Clear existing items
            foreach (var item in playerListItems.Values)
            {{
                Destroy(item);
            }}
            playerListItems.Clear();
            
            // Create new items
            foreach (var player in lobbyPlayers)
            {{
                if (playerListItemPrefab != null && playerListParent != null)
                {{
                    GameObject item = Instantiate(playerListItemPrefab, playerListParent);
                    
                    // Update item UI
                    var nameText = item.transform.Find("NameText")?.GetComponent<TMPro.TextMeshProUGUI>();
                    if (nameText != null)
                    {{
                        string displayName = player.playerName;
                        if (player.isHost) displayName += " (Host)";
                        if (player.isReady) displayName += " ✓";
                        nameText.text = displayName;
                    }}
                    
                    playerListItems[player.clientId] = item;
                }}
            }}
        }}
        
        private void UpdateStartButtonState()
        {{
            if (startGameButton == null) return;
            
            bool isHost = NetworkManager.Singleton.IsHost;
            int readyCount = 0;
            
            foreach (var player in lobbyPlayers)
            {{
                if (player.isReady || player.isHost) readyCount++;
            }}
            
            bool canStart = isHost && 
                           lobbyPlayers.Count >= minPlayers && 
                           readyCount >= lobbyPlayers.Count;
            
            startGameButton.interactable = canStart;
        }}
        
        // Button callbacks
        private void OnReadyClicked()
        {{
            ToggleReadyServerRpc(NetworkManager.Singleton.LocalClientId);
        }}
        
        private void OnStartGameClicked()
        {{
            if (NetworkManager.Singleton.IsHost)
            {{
                StartGameServerRpc();
            }}
        }}
        
        // Server RPCs
        [ServerRpc(RequireOwnership = false)]
        private void ToggleReadyServerRpc(ulong clientId)
        {{
            for (int i = 0; i < lobbyPlayers.Count; i++)
            {{
                if (lobbyPlayers[i].clientId == clientId)
                {{
                    var player = lobbyPlayers[i];
                    player.isReady = !player.isReady;
                    lobbyPlayers[i] = player;
                    
                    Debug.Log($"Player {{clientId}} ready: {{player.isReady}}");
                    break;
                }}
            }}
        }}
        
        [ServerRpc(RequireOwnership = false)]
        private void RequestLobbyStateServerRpc(ServerRpcParams rpcParams = default)
        {{
            // Send current lobby state to requesting client
            SyncLobbyStateClientRpc(new ClientRpcParams
            {{
                Send = new ClientRpcSendParams
                {{
                    TargetClientIds = new ulong[] {{ rpcParams.Receive.SenderClientId }}
                }}
            }});
        }}
        
        [ServerRpc(RequireOwnership = false)]
        private void StartGameServerRpc()
        {{
            if (!NetworkManager.Singleton.IsHost) return;
            
            StartGame();
        }}
        
        // Client RPCs
        [ClientRpc]
        private void SyncLobbyStateClientRpc(ClientRpcParams rpcParams = default)
        {{
            RefreshPlayerList();
        }}
        
        [ClientRpc]
        private void StartGameClientRpc()
        {{
            // Hide lobby UI
            if (lobbyUI != null)
            {{
                lobbyUI.SetActive(false);
            }}
            
            Debug.Log("Game starting!");
        }}
        
        // Game start logic
        private void StartGame()
        {{
            if (!IsServer) return;
            
            // Notify all clients
            StartGameClientRpc();
            
            // Load game scene
            NetworkManager.Singleton.SceneManager.LoadScene(gameSceneName, UnityEngine.SceneManagement.LoadSceneMode.Single);
        }}
        
        // Utility methods
        public int GetPlayerCount()
        {{
            return lobbyPlayers.Count;
        }}
        
        public bool IsFull()
        {{
            return lobbyPlayers.Count >= maxPlayers;
        }}
        
        public bool CanStartGame()
        {{
            if (lobbyPlayers.Count < minPlayers) return false;
            
            int readyCount = 0;
            foreach (var player in lobbyPlayers)
            {{
                if (player.isReady || player.isHost) readyCount++;
            }}
            
            return readyCount >= lobbyPlayers.Count;
        }}
    }}
    
    // Network-serializable player data
    public struct LobbyPlayerData : INetworkSerializable, System.IEquatable<LobbyPlayerData>
    {{
        public ulong clientId;
        public FixedString64Bytes playerName;
        public bool isReady;
        public bool isHost;
        
        public void NetworkSerialize<T>(BufferSerializer<T> serializer) where T : IReaderWriter
        {{
            serializer.SerializeValue(ref clientId);
            serializer.SerializeValue(ref playerName);
            serializer.SerializeValue(ref isReady);
            serializer.SerializeValue(ref isHost);
        }}
        
        public bool Equals(LobbyPlayerData other)
        {{
            return clientId == other.clientId &&
                   playerName.Equals(other.playerName) &&
                   isReady == other.isReady &&
                   isHost == other.isHost;
        }}
    }}'''
        
        return NetworkScript(
            filename="LobbyManager.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="LobbyManager",
            base_class="NetworkBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.UI",
                "Unity.Netcode",
                "Unity.Collections",
                "System.Collections.Generic"
            ],
            framework=NetworkFramework.NETCODE
        )
    
    def _generate_photon_lobby(self, project_name: str, config: LobbyConfig) -> NetworkScript:
        """Generate Photon lobby system"""
        
        code = f'''    public class PhotonLobbyManager : MonoBehaviourPunCallbacks
    {{
        [Header("Lobby Settings")]
        [SerializeField] private int maxPlayers = {config.max_players};
        [SerializeField] private int minPlayers = {config.min_players};
        [SerializeField] private string lobbyName = "{config.lobby_name}";
        
        [Header("UI References")]
        [SerializeField] private GameObject lobbyUI;
        [SerializeField] private Transform roomListParent;
        [SerializeField] private GameObject roomListItemPrefab;
        [SerializeField] private Button createRoomButton;
        [SerializeField] private Button joinRandomButton;
        [SerializeField] private TMP_InputField roomNameInput;
        
        [Header("Room UI")]
        [SerializeField] private GameObject roomUI;
        [SerializeField] private Transform playerListParent;
        [SerializeField] private GameObject playerListItemPrefab;
        [SerializeField] private Button startGameButton;
        [SerializeField] private Button leaveRoomButton;
        
        [Header("Scenes")]
        [SerializeField] private string gameSceneName = "GameScene";
        
        private Dictionary<string, RoomInfo> cachedRoomList = new Dictionary<string, RoomInfo>();
        private Dictionary<int, GameObject> playerListItems = new Dictionary<int, GameObject>();
        
        private void Start()
        {{
            // Connect to Photon
            if (!PhotonNetwork.IsConnected)
            {{
                PhotonNetwork.ConnectUsingSettings();
            }}
            
            // Setup button listeners
            if (createRoomButton != null)
                createRoomButton.onClick.AddListener(OnCreateRoomClicked);
            
            if (joinRandomButton != null)
                joinRandomButton.onClick.AddListener(OnJoinRandomClicked);
            
            if (startGameButton != null)
                startGameButton.onClick.AddListener(OnStartGameClicked);
            
            if (leaveRoomButton != null)
                leaveRoomButton.onClick.AddListener(OnLeaveRoomClicked);
            
            ShowLobbyUI();
        }}
        
        public override void OnConnectedToMaster()
        {{
            Debug.Log("Connected to Photon Master Server");
            PhotonNetwork.JoinLobby();
        }}
        
        public override void OnJoinedLobby()
        {{
            Debug.Log($"Joined lobby: {{lobbyName}}");
            ShowLobbyUI();
        }}
        
        public override void OnRoomListUpdate(List<RoomInfo> roomList)
        {{
            // Update cached room list
            foreach (RoomInfo info in roomList)
            {{
                if (info.RemovedFromList)
                {{
                    cachedRoomList.Remove(info.Name);
                }}
                else
                {{
                    cachedRoomList[info.Name] = info;
                }}
            }}
            
            RefreshRoomList();
        }}
        
        private void RefreshRoomList()
        {{
            // Clear existing items
            foreach (Transform child in roomListParent)
            {{
                Destroy(child.gameObject);
            }}
            
            // Create new items
            foreach (var room in cachedRoomList.Values)
            {{
                if (!room.IsOpen || !room.IsVisible) continue;
                
                GameObject item = Instantiate(roomListItemPrefab, roomListParent);
                
                var nameText = item.transform.Find("RoomNameText")?.GetComponent<TMPro.TextMeshProUGUI>();
                if (nameText != null)
                {{
                    nameText.text = $"{{room.Name}} ({{room.PlayerCount}}/{{room.MaxPlayers}})";
                }}
                
                var joinButton = item.transform.Find("JoinButton")?.GetComponent<Button>();
                if (joinButton != null)
                {{
                    string roomName = room.Name;
                    joinButton.onClick.AddListener(() => PhotonNetwork.JoinRoom(roomName));
                }}
            }}
        }}
        
        private void OnCreateRoomClicked()
        {{
            string roomName = roomNameInput != null ? roomNameInput.text : $"Room_{{Random.Range(1000, 9999}}";
            
            if (string.IsNullOrEmpty(roomName))
            {{
                roomName = $"Room_{{Random.Range(1000, 9999}}";
            }}
            
            RoomOptions options = new RoomOptions
            {{
                MaxPlayers = (byte)maxPlayers,
                IsVisible = true,
                IsOpen = true
            }};
            
            PhotonNetwork.CreateRoom(roomName, options);
        }}
        
        private void OnJoinRandomClicked()
        {{
            PhotonNetwork.JoinRandomRoom();
        }}
        
        public override void OnJoinedRoom()
        {{
            Debug.Log($"Joined room: {{PhotonNetwork.CurrentRoom.Name}}");
            ShowRoomUI();
            RefreshPlayerList();
        }}
        
        public override void OnCreateRoomFailed(short returnCode, string message)
        {{
            Debug.LogError($"Failed to create room: {{message}}");
        }}
        
        public override void OnJoinRoomFailed(short returnCode, string message)
        {{
            Debug.LogError($"Failed to join room: {{message}}");
        }}
        
        public override void OnJoinRandomFailed(short returnCode, string message)
        {{
            Debug.Log("No random room available, creating one...");
            OnCreateRoomClicked();
        }}
        
        public override void OnPlayerEnteredRoom(Player newPlayer)
        {{
            Debug.Log($"Player {{newPlayer.NickName}} joined");
            RefreshPlayerList();
        }}
        
        public override void OnPlayerLeftRoom(Player otherPlayer)
        {{
            Debug.Log($"Player {{otherPlayer.NickName}} left");
            RefreshPlayerList();
        }}
        
        public override void OnMasterClientSwitched(Player newMasterClient)
        {{
            Debug.Log($"New master client: {{newMasterClient.NickName}}");
            UpdateStartButtonState();
        }}
        
        private void RefreshPlayerList()
        {{
            // Clear existing items
            foreach (var item in playerListItems.Values)
            {{
                Destroy(item);
            }}
            playerListItems.Clear();
            
            // Create new items
            foreach (var player in PhotonNetwork.PlayerList)
            {{
                GameObject item = Instantiate(playerListItemPrefab, playerListParent);
                
                var nameText = item.transform.Find("NameText")?.GetComponent<TMPro.TextMeshProUGUI>();
                if (nameText != null)
                {{
                    string displayName = player.NickName;
                    if (player.IsMasterClient) displayName += " (Host)";
                    nameText.text = displayName;
                }}
                
                playerListItems[player.ActorNumber] = item;
            }}
            
            UpdateStartButtonState();
        }}
        
        private void UpdateStartButtonState()
        {{
            if (startGameButton == null) return;
            
            bool canStart = PhotonNetwork.IsMasterClient && 
                           PhotonNetwork.CurrentRoom.PlayerCount >= minPlayers;
            
            startGameButton.interactable = canStart;
        }}
        
        private void OnStartGameClicked()
        {{
            if (!PhotonNetwork.IsMasterClient) return;
            
            // Close room to new players
            PhotonNetwork.CurrentRoom.IsOpen = false;
            PhotonNetwork.CurrentRoom.IsVisible = false;
            
            // Load game scene for all players
            PhotonNetwork.LoadLevel(gameSceneName);
        }}
        
        private void OnLeaveRoomClicked()
        {{
            PhotonNetwork.LeaveRoom();
        }}
        
        public override void OnLeftRoom()
        {{
            Debug.Log("Left room");
            ShowLobbyUI();
            
            // Clear player list
            foreach (var item in playerListItems.Values)
            {{
                Destroy(item);
            }}
            playerListItems.Clear();
        }}
        
        private void ShowLobbyUI()
        {{
            if (lobbyUI != null) lobbyUI.SetActive(true);
            if (roomUI != null) roomUI.SetActive(false);
        }}
        
        private void ShowRoomUI()
        {{
            if (lobbyUI != null) lobbyUI.SetActive(false);
            if (roomUI != null) roomUI.SetActive(true);
        }}
    }}'''
        
        return NetworkScript(
            filename="PhotonLobbyManager.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="PhotonLobbyManager",
            base_class="MonoBehaviourPunCallbacks",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.UI",
                "Photon.Pun",
                "Photon.Realtime",
                "System.Collections.Generic"
            ],
            framework=NetworkFramework.PHOTON
        )
    
    def _generate_mirror_lobby(self, project_name: str, config: LobbyConfig) -> NetworkScript:
        """Generate Mirror lobby system"""
        
        code = f'''    public class MirrorLobbyManager : NetworkBehaviour
    {{
        [Header("Lobby Settings")]
        [SerializeField] private int maxPlayers = {config.max_players};
        [SerializeField] private int minPlayers = {config.min_players};
        
        [Header("UI References")]
        [SerializeField] private GameObject lobbyUI;
        [SerializeField] private Transform playerListParent;
        [SerializeField] private GameObject playerListItemPrefab;
        [SerializeField] private Button startGameButton;
        [SerializeField] private Button readyButton;
        
        [Header("Scenes")]
        [SerializeField] private string gameSceneName = "GameScene";
        
        // Synchronized player list
        private readonly SyncList<LobbyPlayer> lobbyPlayers = new SyncList<LobbyPlayer>();
        
        private Dictionary<int, GameObject> playerListItems = new Dictionary<int, GameObject>();
        
        private void Awake()
        {{
            lobbyPlayers.Callback += OnLobbyPlayersChanged;
            
            if (startGameButton != null)
                startGameButton.onClick.AddListener(OnStartGameClicked);
            
            if (readyButton != null)
                readyButton.onClick.AddListener(OnReadyClicked);
        }}
        
        public override void OnStartServer()
        {{
            base.OnStartServer();
            NetworkServer.OnConnectedEvent += OnServerConnect;
            NetworkServer.OnDisconnectedEvent += OnServerDisconnect;
        }}
        
        public override void OnStopServer()
        {{
            NetworkServer.OnConnectedEvent -= OnServerConnect;
            NetworkServer.OnDisconnectedEvent -= OnServerDisconnect;
            base.OnStopServer();
        }}
        
        private void OnServerConnect(NetworkConnectionToClient conn)
        {{
            var player = new LobbyPlayer
            {{
                connectionId = conn.connectionId,
                playerName = $"Player {{lobbyPlayers.Count + 1}}",
                isReady = false,
                isHost = lobbyPlayers.Count == 0
            }};
            
            lobbyPlayers.Add(player);
            Debug.Log($"Player {{conn.connectionId}} joined lobby");
        }}
        
        private void OnServerDisconnect(NetworkConnectionToClient conn)
        {{
            for (int i = 0; i < lobbyPlayers.Count; i++)
            {{
                if (lobbyPlayers[i].connectionId == conn.connectionId)
                {{
                    lobbyPlayers.RemoveAt(i);
                    Debug.Log($"Player {{conn.connectionId}} left lobby");
                    break;
                }}
            }}
        }}
        
        private void OnLobbyPlayersChanged(SyncList<LobbyPlayer>.Operation op, int index, LobbyPlayer oldItem, LobbyPlayer newItem)
        {{
            RefreshPlayerList();
            UpdateStartButtonState();
        }}
        
        private void RefreshPlayerList()
        {{
            // Clear existing items
            foreach (var item in playerListItems.Values)
            {{
                Destroy(item);
            }}
            playerListItems.Clear();
            
            // Create new items
            foreach (var player in lobbyPlayers)
            {{
                GameObject item = Instantiate(playerListItemPrefab, playerListParent);
                
                var nameText = item.transform.Find("NameText")?.GetComponent<TMPro.TextMeshProUGUI>();
                if (nameText != null)
                {{
                    string displayName = player.playerName;
                    if (player.isHost) displayName += " (Host)";
                    if (player.isReady) displayName += " ✓";
                    nameText.text = displayName;
                }}
                
                playerListItems[player.connectionId] = item;
            }}
        }}
        
        private void UpdateStartButtonState()
        {{
            if (startGameButton == null) return;
            
            bool isHost = isServer;
            int readyCount = 0;
            
            foreach (var player in lobbyPlayers)
            {{
                if (player.isReady || player.isHost) readyCount++;
            }}
            
            bool canStart = isHost && 
                           lobbyPlayers.Count >= minPlayers && 
                           readyCount >= lobbyPlayers.Count;
            
            startGameButton.interactable = canStart;
        }}
        
        private void OnReadyClicked()
        {{
            CmdToggleReady();
        }}
        
        private void OnStartGameClicked()
        {{
            if (isServer)
            {{
                CmdStartGame();
            }}
        }}
        
        [Command(requiresAuthority = false)]
        private void CmdToggleReady(NetworkConnectionToClient sender = null)
        {{
            int connId = sender.connectionId;
            
            for (int i = 0; i < lobbyPlayers.Count; i++)
            {{
                if (lobbyPlayers[i].connectionId == connId)
                {{
                    var player = lobbyPlayers[i];
                    player.isReady = !player.isReady;
                    lobbyPlayers[i] = player;
                    break;
                }}
            }}
        }}
        
        [Command(requiresAuthority = false)]
        private void CmdStartGame()
        {{
            if (!isServer) return;
            
            RpcStartGame();
            NetworkManager.singleton.ServerChangeScene(gameSceneName);
        }}
        
        [ClientRpc]
        private void RpcStartGame()
        {{
            if (lobbyUI != null)
            {{
                lobbyUI.SetActive(false);
            }}
            
            Debug.Log("Game starting!");
        }}
    }}
    
    [System.Serializable]
    public struct LobbyPlayer
    {{
        public int connectionId;
        public string playerName;
        public bool isReady;
        public bool isHost;
    }}'''
        
        return NetworkScript(
            filename="MirrorLobbyManager.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="MirrorLobbyManager",
            base_class="NetworkBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.UI",
                "Mirror",
                "System.Collections.Generic"
            ],
            framework=NetworkFramework.MIRROR
        )
    
    def generate_matchmaking_system(self, project_name: str) -> NetworkScript:
        """Generate matchmaking system for skill-based matching"""
        
        if self.framework == NetworkFramework.PHOTON:
            return self._generate_photon_matchmaking(project_name)
        else:
            return self._generate_basic_matchmaking(project_name)
    
    def _generate_photon_matchmaking(self, project_name: str) -> NetworkScript:
        """Generate Photon matchmaking with skill rating"""
        
        code = '''    public class MatchmakingSystem : MonoBehaviourPunCallbacks
    {
        [Header("Matchmaking Settings")]
        [SerializeField] private int skillRatingRange = 200;
        [SerializeField] private float searchTimeout = 30f;
        
        private int playerSkillRating;
        private float searchStartTime;
        private bool isSearching = false;
        
        public void StartMatchmaking(int skillRating)
        {
            if (isSearching) return;
            
            playerSkillRating = skillRating;
            isSearching = true;
            searchStartTime = Time.time;
            
            Debug.Log($"Starting matchmaking with skill rating: {skillRating}");
            
            // Set custom properties for matchmaking
            ExitGames.Client.Photon.Hashtable playerProps = new ExitGames.Client.Photon.Hashtable
            {
                { "SkillRating", skillRating }
            };
            PhotonNetwork.LocalPlayer.SetCustomProperties(playerProps);
            
            // Try to find match
            TryFindMatch();
        }
        
        public void CancelMatchmaking()
        {
            isSearching = false;
            Debug.Log("Matchmaking cancelled");
        }
        
        private void Update()
        {
            if (!isSearching) return;
            
            // Check timeout
            if (Time.time - searchStartTime > searchTimeout)
            {
                Debug.Log("Matchmaking timeout, expanding search range");
                skillRatingRange += 100;
                searchStartTime = Time.time;
            }
        }
        
        private void TryFindMatch()
        {
            // Calculate skill range
            int minRating = playerSkillRating - skillRatingRange;
            int maxRating = playerSkillRating + skillRatingRange;
            
            // Filter for rooms within skill range
            ExitGames.Client.Photon.Hashtable expectedProps = new ExitGames.Client.Photon.Hashtable();
            string[] lobbyPropertyKeys = new string[] { "SkillRating" };
            
            TypedLobby skillLobby = new TypedLobby("SkillMatchmaking", LobbyType.SqlLobby);
            
            // Try SQL query for skill-based matching
            string sqlFilter = $"SkillRating >= {minRating} AND SkillRating <= {maxRating}";
            PhotonNetwork.JoinRandomRoom(expectedProps, 0, MatchmakingMode.FillRoom, skillLobby, sqlFilter);
        }
        
        public override void OnJoinRandomFailed(short returnCode, string message)
        {
            if (!isSearching) return;
            
            Debug.Log("No suitable room found, creating one...");
            
            // Create room with skill rating
            RoomOptions options = new RoomOptions
            {
                MaxPlayers = 4,
                IsVisible = true,
                IsOpen = true,
                CustomRoomProperties = new ExitGames.Client.Photon.Hashtable
                {
                    { "SkillRating", playerSkillRating }
                },
                CustomRoomPropertiesForLobby = new string[] { "SkillRating" }
            };
            
            PhotonNetwork.CreateRoom(null, options, TypedLobby.Default);
        }
        
        public override void OnJoinedRoom()
        {
            isSearching = false;
            Debug.Log($"Match found! Room: {PhotonNetwork.CurrentRoom.Name}");
        }
        
        public override void OnCreatedRoom()
        {
            Debug.Log("Created new matchmaking room, waiting for players...");
        }
    }'''
        
        return NetworkScript(
            filename="MatchmakingSystem.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="MatchmakingSystem",
            base_class="MonoBehaviourPunCallbacks",
            code=code,
            dependencies=[
                "UnityEngine",
                "Photon.Pun",
                "Photon.Realtime"
            ],
            framework=NetworkFramework.PHOTON
        )
    
    def _generate_basic_matchmaking(self, project_name: str) -> NetworkScript:
        """Generate basic matchmaking system"""
        
        code = '''    public class BasicMatchmaking : MonoBehaviour
    {
        [Header("Matchmaking Settings")]
        [SerializeField] private int maxSearchTime = 30;
        
        private float searchStartTime;
        private bool isSearching = false;
        
        public void StartMatchmaking()
        {
            if (isSearching) return;
            
            isSearching = true;
            searchStartTime = Time.time;
            
            Debug.Log("Starting matchmaking...");
            
            // Basic matchmaking logic - join any available room
            TryFindMatch();
        }
        
        public void CancelMatchmaking()
        {
            isSearching = false;
            Debug.Log("Matchmaking cancelled");
        }
        
        private void Update()
        {
            if (!isSearching) return;
            
            if (Time.time - searchStartTime > maxSearchTime)
            {
                Debug.Log("Matchmaking timeout");
                isSearching = false;
            }
        }
        
        private void TryFindMatch()
        {
            // Implementation depends on networking framework
            Debug.Log("Searching for match...");
        }
    }'''
        
        return NetworkScript(
            filename="BasicMatchmaking.cs",
            namespace=f"{project_name}.Multiplayer",
            class_name="BasicMatchmaking",
            base_class="MonoBehaviour",
            code=code,
            dependencies=["UnityEngine"],
            framework=self.framework
        )
