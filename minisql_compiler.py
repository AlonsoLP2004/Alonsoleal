import re

class MiniSQLCompiler:
    def __init__(self):
        # Palabras reservadas
        self.reserved_words = {'INSERT', 'SHOW', 'estudiante', 'curso'}
        
        # Patrones regex para validación semántica
        self.codigo_estudiante_pattern = r'^202[0-9]-[0-9]{5}$'
        self.codigo_curso_pattern = r'^[A-Z]{3}[0-9]{3}$'
        
    def analisis_lexico(self, linea):
        """
        Análisis léxico: separar tokens e identificar su tipo
        """
        # Remover comentarios (todo después de #)
        if '#' in linea:
            linea = linea[:linea.index('#')].strip()
        
        # Dividir en tokens
        tokens = linea.split()
        
        if not tokens:
            return []
        
        # Remover punto y coma del último token si existe
        if tokens and tokens[-1].endswith(';'):
            tokens[-1] = tokens[-1][:-1]
            tokens.append(';')
        
        token_info = []
        for token in tokens:
            if token in self.reserved_words:
                token_info.append(('RESERVED', token))
            elif token == ';':
                token_info.append(('SEMICOLON', token))
            elif re.match(r'^[a-zA-Z]+$', token):
                token_info.append(('IDENTIFIER', token))
            elif re.match(r'^202[0-9]-[0-9]{5}$', token):
                token_info.append(('CODIGO_ESTUDIANTE', token))
            elif re.match(r'^[A-Z]{3}[0-9]{3}$', token):
                token_info.append(('CODIGO_CURSO', token))
            elif re.match(r'^[A-Za-z0-9-]+$', token):
                token_info.append(('CODIGO_INVALIDO', token))
            else:
                token_info.append(('ERROR', token))
        
        return token_info
    
    def analisis_sintactico(self, tokens):
        """
        Análisis sintáctico: verificar que cumple la gramática
        """
        if len(tokens) == 0:
            return False, "Línea vacía"
        
        # Extraer solo los valores de los tokens
        token_values = [token[1] for token in tokens]
        
        # Verificar que termine con punto y coma
        if not token_values or token_values[-1] != ';':
            return False, "Falta punto y coma al final"
        
        # Remover el punto y coma para el análisis
        token_values = token_values[:-1]
        
        if len(token_values) < 2:
            return False, "Instrucción incompleta"
        
        # Analizar según el primer token
        if token_values[0] == 'INSERT':
            if len(token_values) != 4:
                return False, "INSERT requiere exactamente 4 elementos"
            
            if token_values[1] == 'estudiante':
                # INSERT estudiante <nombre> <codigo_estudiante>
                return True, "INSERT_ESTUDIANTE"
            elif token_values[1] == 'curso':
                # INSERT curso <nombre> <codigo_curso>
                return True, "INSERT_CURSO"
            else:
                return False, "Después de INSERT debe ir 'estudiante' o 'curso'"
        
        elif token_values[0] == 'SHOW':
            if len(token_values) != 3:
                return False, "SHOW requiere exactamente 3 elementos"
            
            if token_values[1] == 'estudiante':
                # SHOW estudiante <nombre>
                return True, "SHOW_ESTUDIANTE"
            elif token_values[1] == 'curso':
                # SHOW curso <codigo_curso>
                return True, "SHOW_CURSO"
            else:
                return False, "Después de SHOW debe ir 'estudiante' o 'curso'"
        
        else:
            return False, "Instrucción debe comenzar con INSERT o SHOW"
    
    def analisis_semantico(self, tokens, tipo_instruccion):
        """
        Análisis semántico: validar códigos con regex
        """
        token_values = [token[1] for token in tokens if token[1] != ';']
        
        if tipo_instruccion == "INSERT_ESTUDIANTE":
            nombre = token_values[2]
            codigo = token_values[3]
            
            # Validar nombre (solo letras)
            if not re.match(r'^[a-zA-Z]+$', nombre):
                return False, "nombre de estudiante inválido (solo letras)"
            
            # Validar código estudiante
            if not re.match(self.codigo_estudiante_pattern, codigo):
                return False, "código de estudiante inválido (formato: 202X-XXXXX)"
        
        elif tipo_instruccion == "INSERT_CURSO":
            nombre = token_values[2]
            codigo = token_values[3]
            
            # Validar nombre (solo letras)
            if not re.match(r'^[a-zA-Z]+$', nombre):
                return False, "nombre de curso inválido (solo letras)"
            
            # Validar código curso
            if not re.match(self.codigo_curso_pattern, codigo):
                return False, "código de curso inválido (formato: XXX999)"
        
        elif tipo_instruccion == "SHOW_ESTUDIANTE":
            nombre = token_values[2]
            
            # Validar nombre (solo letras)
            if not re.match(r'^[a-zA-Z]+$', nombre):
                return False, "nombre de estudiante inválido (solo letras)"
        
        elif tipo_instruccion == "SHOW_CURSO":
            codigo = token_values[2]
            
            # Validar código curso
            if not re.match(self.codigo_curso_pattern, codigo):
                return False, "código de curso inválido (formato: XXX999)"
        
        return True, "Válido"
    
    def procesar_instruccion(self, linea):
        """
        Procesar una instrucción completa
        """
        linea = linea.strip()
        
        if not linea or linea.startswith('#'):
            return "# Comentario o línea vacía"
        
        # 1. Análisis léxico
        tokens = self.analisis_lexico(linea)
        
        if not tokens:
            return "Error: línea vacía"
        
        # 2. Análisis sintáctico
        valido_sintaxis, resultado = self.analisis_sintactico(tokens)
        
        if not valido_sintaxis:
            return f"Error: {resultado}"
        
        tipo_instruccion = resultado
        
        # 3. Análisis semántico
        valido_semantica, mensaje = self.analisis_semantico(tokens, tipo_instruccion)
        
        if not valido_semantica:
            return f"Error: {mensaje}"
        
        # 4. Ejecución simulada
        return "Instrucción válida: ejecutada"
    
    def procesar_archivo(self, nombre_archivo):
        """
        Procesar múltiples instrucciones desde un archivo
        """
        try:
            with open(nombre_archivo, 'r', encoding='utf-8') as archivo:
                lineas = archivo.readlines()
            
            resultados = []
            for i, linea in enumerate(lineas, 1):
                resultado = self.procesar_instruccion(linea)
                if not resultado.startswith('#'):
                    resultados.append(f"Línea {i}: {resultado}")
            
            return resultados
        
        except FileNotFoundError:
            return [f"Error: No se pudo encontrar el archivo {nombre_archivo}"]
        except Exception as e:
            return [f"Error al leer el archivo: {str(e)}"]

def crear_archivo_prueba():
    """
    Crear archivo de prueba programa.txt
    """
    contenido = """INSERT estudiante Alonso 2025-10041;
INSERT curso Compiladores SIS305;
SHOW estudiante Alonso;
SHOW curso MAT101;
INSERT curso BasesDeDatos MATH01; # Error en formato
INSERT estudiante Sinai 2025-10419;
SHOW curso SIS305;
INSERT estudiante Deyner 2025-71429;
SHOW estudiante Andreína;
INSERT curso Matematicas MAT999;"""
    
    with open('programa.txt', 'w', encoding='utf-8') as archivo:
        archivo.write(contenido)
    
    print("Archivo programa.txt creado exitosamente")

def main():
    compilador = MiniSQLCompiler()
    
    print("=== COMPILADOR MiniSQL-U ===")
    print()
    
    # Crear archivo de prueba
    crear_archivo_prueba()
    
    # Procesar archivo
    print("Procesando archivo programa.txt:")
    print("-" * 40)
    
    resultados = compilador.procesar_archivo('programa.txt')
    
    for resultado in resultados:
        print(resultado)
    
    print()
    print("-" * 40)
    print("Procesamiento completado")

if __name__ == "__main__":
    main()
