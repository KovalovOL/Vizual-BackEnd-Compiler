from app.nodes.base import Node

def compile_dict_value(v):
    """
    Обробляє значення для dict операцій:
    - %value% -> 'value' (строка без %)
    - body.id -> body.id (змінна Python)
    - "key" -> "key" (рядок у лапках)
    - key -> key (змінна Python або ключ dict)
    """
    if isinstance(v, str):
        # %value% -> string literal (без %)
        if v.startswith("%") and v.endswith("%"):
            return repr(v[1:-1])
        
        # body.xxx, query.xxx, path.xxx -> змінна Python
        if any(v.startswith(prefix) for prefix in ["body.", "query.", "path.", "headers.", "params."]):
            return v
        
        # Якщо це звичайний рядок без спец. префіксів
        # У DictCreate/Update це може бути ключ dict, тому треба обережно
        return v
    
    # bool, int, float, None -> literal
    return repr(v)


class DictCreateNode(Node):
    def generate(self):
        k = self.config["key"]
        v = self.config["value"]
        out = self.config["output_field"]
        
        # Обробляємо key та value
        key_str = compile_dict_value(k)
        val_str = compile_dict_value(v)
        
        return f"{out} = {{ {key_str}: {val_str} }}"
    

class DictUpdateNode(Node):
    def generate(self):
        d = self.config["dict"]
        k = self.config["key"]
        v = self.config["value"]
        
        # Обробляємо key та value
        key_str = compile_dict_value(k)
        val_str = compile_dict_value(v)
        
        return f"{d}[{key_str}] = {val_str}"
    

class DictGetNode(Node):
    def generate(self):
        d = self.config["dict"]
        k = self.config["key"]
        out = self.config["output_field"]
        
        # Обробляємо key
        key_str = compile_dict_value(k)
        
        return f"{out} = {d}[{key_str}]"