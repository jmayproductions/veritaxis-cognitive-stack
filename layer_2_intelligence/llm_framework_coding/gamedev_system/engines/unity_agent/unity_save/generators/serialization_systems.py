"""
Unity Save System Intelligence - Serialization Generators
Module #173

Generates Unity C# code for serialization systems:
- Binary serializer
- JSON serializer
- Object serializer
"""


class SerializationGenerator:
    """Generate Unity C# code for serialization systems"""
    
    def __init__(self):
        self.namespace = "Game.SaveSystem"
    
    def generate_binary_serializer(self) -> str:
        """
        Generate BinarySerializer
        
        Features:
        - Binary file format
        - Compression
        - Fast serialization
        - Small file sizes
        """
        
        return '''using UnityEngine;
using System;
using System.IO;
using System.Runtime.Serialization.Formatters.Binary;
using System.IO.Compression;

namespace Game.SaveSystem
{
    /// <summary>
    /// Binary serialization for fast, compact saves
    /// </summary>
    public class BinarySerializer
    {
        [System.Serializable]
        public class BinarySettings
        {
            public bool useCompression = true;
            public CompressionLevel compressionLevel = CompressionLevel.Optimal;
            public bool validateOnLoad = true;
        }
        
        private BinarySettings settings;
        
        public BinarySerializer(BinarySettings settings = null)
        {
            this.settings = settings ?? new BinarySettings();
        }
        
        /// <summary>
        /// Serialize object to binary file
        /// </summary>
        public bool SerializeToFile<T>(T data, string filePath)
        {
            try
            {
                BinaryFormatter formatter = new BinaryFormatter();
                
                using (FileStream fileStream = File.Create(filePath))
                {
                    if (settings.useCompression)
                    {
                        using (GZipStream compressionStream = new GZipStream(fileStream, settings.compressionLevel))
                        {
                            formatter.Serialize(compressionStream, data);
                        }
                    }
                    else
                    {
                        formatter.Serialize(fileStream, data);
                    }
                }
                
                Debug.Log($"Serialized to: {filePath}");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"Serialization failed: {e.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Deserialize object from binary file
        /// </summary>
        public T DeserializeFromFile<T>(string filePath)
        {
            try
            {
                if (!File.Exists(filePath))
                {
                    Debug.LogError($"File not found: {filePath}");
                    return default(T);
                }
                
                BinaryFormatter formatter = new BinaryFormatter();
                
                using (FileStream fileStream = File.OpenRead(filePath))
                {
                    T data;
                    
                    if (settings.useCompression)
                    {
                        using (GZipStream compressionStream = new GZipStream(fileStream, CompressionMode.Decompress))
                        {
                            data = (T)formatter.Deserialize(compressionStream);
                        }
                    }
                    else
                    {
                        data = (T)formatter.Deserialize(fileStream);
                    }
                    
                    if (settings.validateOnLoad && !ValidateData(data))
                    {
                        Debug.LogError("Data validation failed");
                        return default(T);
                    }
                    
                    Debug.Log("Deserialization successful");
                    return data;
                }
            }
            catch (Exception e)
            {
                Debug.LogError($"Deserialization failed: {e.Message}");
                return default(T);
            }
        }
        
        /// <summary>
        /// Serialize object to byte array
        /// </summary>
        public byte[] SerializeToBytes<T>(T data)
        {
            try
            {
                BinaryFormatter formatter = new BinaryFormatter();
                
                using (MemoryStream memoryStream = new MemoryStream())
                {
                    if (settings.useCompression)
                    {
                        using (GZipStream compressionStream = new GZipStream(memoryStream, settings.compressionLevel))
                        {
                            formatter.Serialize(compressionStream, data);
                        }
                    }
                    else
                    {
                        formatter.Serialize(memoryStream, data);
                    }
                    
                    return memoryStream.ToArray();
                }
            }
            catch (Exception e)
            {
                Debug.LogError($"Serialization to bytes failed: {e.Message}");
                return null;
            }
        }
        
        /// <summary>
        /// Deserialize object from byte array
        /// </summary>
        public T DeserializeFromBytes<T>(byte[] bytes)
        {
            try
            {
                BinaryFormatter formatter = new BinaryFormatter();
                
                using (MemoryStream memoryStream = new MemoryStream(bytes))
                {
                    T data;
                    
                    if (settings.useCompression)
                    {
                        using (GZipStream compressionStream = new GZipStream(memoryStream, CompressionMode.Decompress))
                        {
                            data = (T)formatter.Deserialize(compressionStream);
                        }
                    }
                    else
                    {
                        data = (T)formatter.Deserialize(memoryStream);
                    }
                    
                    return data;
                }
            }
            catch (Exception e)
            {
                Debug.LogError($"Deserialization from bytes failed: {e.Message}");
                return default(T);
            }
        }
        
        /// <summary>
        /// Get file size
        /// </summary>
        public long GetFileSize(string filePath)
        {
            if (File.Exists(filePath))
            {
                FileInfo fileInfo = new FileInfo(filePath);
                return fileInfo.Length;
            }
            return 0;
        }
        
        /// <summary>
        /// Calculate compression ratio
        /// </summary>
        public float GetCompressionRatio(string filePath, object data)
        {
            if (!File.Exists(filePath))
                return 0;
            
            long compressedSize = GetFileSize(filePath);
            byte[] uncompressedBytes = SerializeToBytes(data);
            long uncompressedSize = uncompressedBytes?.Length ?? 0;
            
            if (uncompressedSize == 0)
                return 0;
            
            return (float)compressedSize / uncompressedSize;
        }
        
        private bool ValidateData<T>(T data)
        {
            if (data == null)
                return false;
            
            // Add custom validation logic here
            
            return true;
        }
    }
}'''
    
    def generate_json_serializer(self) -> str:
        """
        Generate JSONSerializer
        
        Features:
        - Human-readable format
        - Pretty printing
        - Type handling
        - Validation
        """
        
        return '''using UnityEngine;
using System;
using System.IO;
using System.Text;

namespace Game.SaveSystem
{
    /// <summary>
    /// JSON serialization for human-readable saves
    /// </summary>
    public class JSONSerializer
    {
        [System.Serializable]
        public class JSONSettings
        {
            public bool prettyPrint = true;
            public bool includeTypeInfo = false;
            public bool validateSchema = true;
            public Encoding encoding = null;
        }
        
        private JSONSettings settings;
        
        public JSONSerializer(JSONSettings settings = null)
        {
            this.settings = settings ?? new JSONSettings();
            
            if (this.settings.encoding == null)
            {
                this.settings.encoding = Encoding.UTF8;
            }
        }
        
        /// <summary>
        /// Serialize object to JSON file
        /// </summary>
        public bool SerializeToFile<T>(T data, string filePath)
        {
            try
            {
                string json = JsonUtility.ToJson(data, settings.prettyPrint);
                
                File.WriteAllText(filePath, json, settings.encoding);
                
                Debug.Log($"Serialized to JSON: {filePath}");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"JSON serialization failed: {e.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Deserialize object from JSON file
        /// </summary>
        public T DeserializeFromFile<T>(string filePath)
        {
            try
            {
                if (!File.Exists(filePath))
                {
                    Debug.LogError($"File not found: {filePath}");
                    return default(T);
                }
                
                string json = File.ReadAllText(filePath, settings.encoding);
                
                if (settings.validateSchema && !ValidateJSON(json))
                {
                    Debug.LogError("JSON validation failed");
                    return default(T);
                }
                
                T data = JsonUtility.FromJson<T>(json);
                
                Debug.Log("JSON deserialization successful");
                return data;
            }
            catch (Exception e)
            {
                Debug.LogError($"JSON deserialization failed: {e.Message}");
                return default(T);
            }
        }
        
        /// <summary>
        /// Serialize object to JSON string
        /// </summary>
        public string SerializeToString<T>(T data)
        {
            try
            {
                return JsonUtility.ToJson(data, settings.prettyPrint);
            }
            catch (Exception e)
            {
                Debug.LogError($"JSON serialization to string failed: {e.Message}");
                return null;
            }
        }
        
        /// <summary>
        /// Deserialize object from JSON string
        /// </summary>
        public T DeserializeFromString<T>(string json)
        {
            try
            {
                if (string.IsNullOrEmpty(json))
                {
                    Debug.LogError("JSON string is null or empty");
                    return default(T);
                }
                
                if (settings.validateSchema && !ValidateJSON(json))
                {
                    Debug.LogError("JSON validation failed");
                    return default(T);
                }
                
                return JsonUtility.FromJson<T>(json);
            }
            catch (Exception e)
            {
                Debug.LogError($"JSON deserialization from string failed: {e.Message}");
                return default(T);
            }
        }
        
        /// <summary>
        /// Merge JSON files
        /// </summary>
        public bool MergeJSONFiles(string file1, string file2, string outputFile)
        {
            try
            {
                string json1 = File.ReadAllText(file1, settings.encoding);
                string json2 = File.ReadAllText(file2, settings.encoding);
                
                // Simple merge (this is basic - extend for your needs)
                string merged = $"{{{json1.Trim('{', '}')} , {json2.Trim('{', '}')}}}";
                
                File.WriteAllText(outputFile, merged, settings.encoding);
                
                Debug.Log("JSON files merged successfully");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"JSON merge failed: {e.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Format JSON string
        /// </summary>
        public string FormatJSON(string json)
        {
            if (string.IsNullOrEmpty(json))
                return json;
            
            try
            {
                // Parse and re-serialize with pretty print
                var tempObj = JsonUtility.FromJson<object>(json);
                return JsonUtility.ToJson(tempObj, true);
            }
            catch
            {
                return json;
            }
        }
        
        /// <summary>
        /// Minify JSON string
        /// </summary>
        public string MinifyJSON(string json)
        {
            if (string.IsNullOrEmpty(json))
                return json;
            
            try
            {
                var tempObj = JsonUtility.FromJson<object>(json);
                return JsonUtility.ToJson(tempObj, false);
            }
            catch
            {
                return json;
            }
        }
        
        /// <summary>
        /// Validate JSON format
        /// </summary>
        private bool ValidateJSON(string json)
        {
            if (string.IsNullOrEmpty(json))
                return false;
            
            json = json.Trim();
            
            if ((json.StartsWith("{") && json.EndsWith("}")) ||
                (json.StartsWith("[") && json.EndsWith("]")))
            {
                try
                {
                    JsonUtility.FromJson<object>(json);
                    return true;
                }
                catch
                {
                    return false;
                }
            }
            
            return false;
        }
        
        /// <summary>
        /// Get file size
        /// </summary>
        public long GetFileSize(string filePath)
        {
            if (File.Exists(filePath))
            {
                FileInfo fileInfo = new FileInfo(filePath);
                return fileInfo.Length;
            }
            return 0;
        }
    }
}'''
    
    def generate_object_serializer(self) -> str:
        """
        Generate ObjectSerializer
        
        Features:
        - Custom object serialization
        - Reference tracking
        - Circular reference handling
        - Type preservation
        """
        
        return '''using UnityEngine;
using System;
using System.Collections.Generic;
using System.Reflection;

namespace Game.SaveSystem
{
    /// <summary>
    /// Advanced object serialization with reference tracking
    /// </summary>
    public class ObjectSerializer
    {
        [System.Serializable]
        public class SerializedObject
        {
            public string typeName;
            public List<SerializedField> fields = new List<SerializedField>();
        }
        
        [System.Serializable]
        public class SerializedField
        {
            public string fieldName;
            public string fieldType;
            public string value;
            public int referenceId = -1;
        }
        
        private Dictionary<object, int> objectReferences = new Dictionary<object, int>();
        private Dictionary<int, object> referenceObjects = new Dictionary<int, object>();
        private int nextReferenceId = 0;
        
        /// <summary>
        /// Serialize object with reference tracking
        /// </summary>
        public SerializedObject Serialize(object obj)
        {
            if (obj == null)
                return null;
            
            objectReferences.Clear();
            nextReferenceId = 0;
            
            return SerializeInternal(obj);
        }
        
        private SerializedObject SerializeInternal(object obj)
        {
            if (obj == null)
                return null;
            
            Type type = obj.GetType();
            SerializedObject serialized = new SerializedObject
            {
                typeName = type.FullName
            };
            
            // Track reference
            if (!type.IsValueType && !objectReferences.ContainsKey(obj))
            {
                objectReferences[obj] = nextReferenceId++;
            }
            
            // Get all fields
            FieldInfo[] fields = type.GetFields(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            
            foreach (FieldInfo field in fields)
            {
                // Skip non-serializable fields
                if (field.IsNotSerialized)
                    continue;
                
                SerializedField serializedField = new SerializedField
                {
                    fieldName = field.Name,
                    fieldType = field.FieldType.FullName
                };
                
                object fieldValue = field.GetValue(obj);
                
                if (fieldValue == null)
                {
                    serializedField.value = "null";
                }
                else if (field.FieldType.IsValueType || field.FieldType == typeof(string))
                {
                    serializedField.value = fieldValue.ToString();
                }
                else if (objectReferences.TryGetValue(fieldValue, out int refId))
                {
                    // Circular reference
                    serializedField.referenceId = refId;
                    serializedField.value = $"ref:{refId}";
                }
                else
                {
                    // Serialize nested object
                    serializedField.value = JsonUtility.ToJson(SerializeInternal(fieldValue));
                }
                
                serialized.fields.Add(serializedField);
            }
            
            return serialized;
        }
        
        /// <summary>
        /// Deserialize object with reference tracking
        /// </summary>
        public T Deserialize<T>(SerializedObject serialized)
        {
            referenceObjects.Clear();
            
            object obj = DeserializeInternal(serialized);
            return (T)obj;
        }
        
        private object DeserializeInternal(SerializedObject serialized)
        {
            if (serialized == null)
                return null;
            
            Type type = Type.GetType(serialized.typeName);
            if (type == null)
            {
                Debug.LogError($"Type not found: {serialized.typeName}");
                return null;
            }
            
            object obj = Activator.CreateInstance(type);
            
            foreach (SerializedField field in serialized.fields)
            {
                FieldInfo fieldInfo = type.GetField(field.fieldName, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
                
                if (fieldInfo == null)
                    continue;
                
                if (field.value == "null")
                {
                    fieldInfo.SetValue(obj, null);
                }
                else if (field.referenceId >= 0)
                {
                    // Handle circular reference
                    if (referenceObjects.TryGetValue(field.referenceId, out object referencedObj))
                    {
                        fieldInfo.SetValue(obj, referencedObj);
                    }
                }
                else if (fieldInfo.FieldType.IsValueType || fieldInfo.FieldType == typeof(string))
                {
                    // Parse value type
                    object value = Convert.ChangeType(field.value, fieldInfo.FieldType);
                    fieldInfo.SetValue(obj, value);
                }
                else
                {
                    // Deserialize nested object
                    SerializedObject nestedSerialized = JsonUtility.FromJson<SerializedObject>(field.value);
                    object nestedObj = DeserializeInternal(nestedSerialized);
                    fieldInfo.SetValue(obj, nestedObj);
                }
            }
            
            return obj;
        }
        
        /// <summary>
        /// Clone object using serialization
        /// </summary>
        public T Clone<T>(T original)
        {
            SerializedObject serialized = Serialize(original);
            return Deserialize<T>(serialized);
        }
        
        /// <summary>
        /// Deep copy object
        /// </summary>
        public void DeepCopy(object source, object destination)
        {
            if (source == null || destination == null)
                return;
            
            Type type = source.GetType();
            
            if (type != destination.GetType())
            {
                Debug.LogError("Source and destination types must match");
                return;
            }
            
            FieldInfo[] fields = type.GetFields(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            
            foreach (FieldInfo field in fields)
            {
                if (field.IsNotSerialized)
                    continue;
                
                object value = field.GetValue(source);
                field.SetValue(destination, value);
            }
        }
    }
}'''
    
    def generate_all_serialization_systems(self) -> dict:
        """Generate all serialization systems"""
        
        return {
            "BinarySerializer.cs": self.generate_binary_serializer(),
            "JSONSerializer.cs": self.generate_json_serializer(),
            "ObjectSerializer.cs": self.generate_object_serializer()
        }


if __name__ == "__main__":
    generator = SerializationGenerator()
    
    print("Unity Save System Intelligence - Serialization")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. BinarySerializer - Fast, compact binary format")
    print("  2. JSONSerializer - Human-readable JSON format")
    print("  3. ObjectSerializer - Advanced reference tracking")
    print("\n" + "=" * 60)
