"""
GameMaker Core GML Engine - Production Grade
GML utilities, data structures, helper functions, macros
"""

class GmCoreGmlEngine:
    def __init__(self):
        self.name = "gm_core_gml"
        self.category = "Core Systems"
        self.version = "2.0.0"
        
    def generate_gml_utilities(self):
        return """
/// @description Core GML Utilities and Data Structures

#region Array Utilities

/// @function array_find(array, value)
/// @param {Array} array
/// @param {Any} value
/// @returns {Real}
function array_find(array, value) {
    for (var i = 0; i < array_length(array); i++) {
        if (array[i] == value) return i;
    }
    return -1;
}

/// @function array_contains(array, value)
/// @param {Array} array
/// @param {Any} value
/// @returns {Bool}
function array_contains(array, value) {
    return array_find(array, value) != -1;
}

/// @function array_remove(array, value)
/// @param {Array} array
/// @param {Any} value
/// @returns {Array}
function array_remove(array, value) {
    var index = array_find(array, value);
    if (index != -1) {
        array_delete(array, index, 1);
    }
    return array;
}

/// @function array_shuffle(array)
/// @param {Array} array
/// @returns {Array}
function array_shuffle(array) {
    var n = array_length(array);
    for (var i = n - 1; i > 0; i--) {
        var j = irandom(i);
        var temp = array[i];
        array[i] = array[j];
        array[j] = temp;
    }
    return array;
}

/// @function array_sum(array)
/// @param {Array} array
/// @returns {Real}
function array_sum(array) {
    var total = 0;
    for (var i = 0; i < array_length(array); i++) {
        total += array[i];
    }
    return total;
}

#endregion

#region String Utilities

/// @function string_split(str, delimiter)
/// @param {String} str
/// @param {String} delimiter
/// @returns {Array}
function string_split(str, delimiter) {
    var result = [];
    var count = 0;
    var pos = 0;
    var next_pos = string_pos(delimiter, str);
    
    while (next_pos > 0) {
        result[count++] = string_copy(str, pos + 1, next_pos - pos - 1);
        pos = next_pos + string_length(delimiter) - 1;
        str = string_delete(str, 1, pos);
        next_pos = string_pos(delimiter, str);
        pos = 0;
    }
    
    result[count] = str;
    return result;
}

/// @function string_contains(str, substring)
/// @param {String} str
/// @param {String} substring
/// @returns {Bool}
function string_contains(str, substring) {
    return string_pos(substring, str) > 0;
}

/// @function string_pad_left(str, length, char)
/// @param {String} str
/// @param {Real} length
/// @param {String} char
/// @returns {String}
function string_pad_left(str, length, char = " ") {
    while (string_length(str) < length) {
        str = char + str;
    }
    return str;
}

#endregion

#region Math Utilities

/// @function lerp_smooth(a, b, amount, delta_time)
/// @param {Real} a
/// @param {Real} b
/// @param {Real} amount
/// @param {Real} delta_time
/// @returns {Real}
function lerp_smooth(a, b, amount, delta_time) {
    return lerp(a, b, 1 - power(1 - amount, delta_time));
}

/// @function clamp_abs(value, max_abs)
/// @param {Real} value
/// @param {Real} max_abs
/// @returns {Real}
function clamp_abs(value, max_abs) {
    return clamp(value, -max_abs, max_abs);
}

/// @function approach(start, target, shift)
/// @param {Real} start
/// @param {Real} target
/// @param {Real} shift
/// @returns {Real}
function approach(start, target, shift) {
    if (start < target) {
        return min(start + shift, target);
    } else {
        return max(start - shift, target);
    }
}

/// @function wave(from, to, duration, offset)
/// @param {Real} from
/// @param {Real} to
/// @param {Real} duration
/// @param {Real} offset
/// @returns {Real}
function wave(from, to, duration, offset = 0) {
    var range = to - from;
    var half = range / 2;
    return from + half + sin((current_time + offset) / duration * pi * 2) * half;
}

#endregion

#region Data Structure Helpers

/// @function ds_list_to_array(list_id)
/// @param {Id.DsList} list_id
/// @returns {Array}
function ds_list_to_array(list_id) {
    var size = ds_list_size(list_id);
    var arr = array_create(size);
    for (var i = 0; i < size; i++) {
        arr[i] = ds_list_find_value(list_id, i);
    }
    return arr;
}

/// @function ds_list_shuffle(list_id)
/// @param {Id.DsList} list_id
function ds_list_shuffle(list_id) {
    var size = ds_list_size(list_id);
    for (var i = size - 1; i > 0; i--) {
        var j = irandom(i);
        var temp = ds_list_find_value(list_id, i);
        ds_list_replace(list_id, i, ds_list_find_value(list_id, j));
        ds_list_replace(list_id, j, temp);
    }
}

#endregion

show_debug_message("Core GML Utilities loaded - Production Grade v2.0");
"""
