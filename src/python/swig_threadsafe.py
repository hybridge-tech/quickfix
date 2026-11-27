"""Saca el move-to-front de SWIG_TypeCheck/SWIG_TypeCheckStruct en el wrapper generado.

Sin GIL (python 3.14t, PYTHON_GIL=0) dos threads reordenando a la vez la lista de casts la
corrompen y un tipo queda inconvertible hasta reiniciar el proceso. Sin el reorden la lista
solo se escribe al importar el modulo.
"""
import re
import sys

MOVE_TO_FRONT = re.compile(
    r"if \(iter == ty->cast\)\s*return iter;\s*"
    r"/\* Move iter to the top of the linked list \*/\s*"
    r"iter->prev->next = iter->next;\s*"
    r"if \(iter->next\)\s*iter->next->prev = iter->prev;\s*"
    r"iter->next = ty->cast;\s*"
    r"iter->prev = 0;\s*"
    r"if \(ty->cast\) ty->cast->prev = iter;\s*"
    r"ty->cast = iter;\s*"
    r"return iter;"
)
MARK = "/* hybridge: sin move-to-front, thread-safe sin GIL */"

path = sys.argv[1]
src = open(path).read()
if src.count(MARK) == 2:
    sys.exit(0)
out, n = MOVE_TO_FRONT.subn(f"{MARK}\n        return iter;", src)
if n != 2:
    sys.exit(f"swig_threadsafe: esperaba 2 bloques move-to-front en {path}, encontre {n}")
open(path, "w").write(out)
