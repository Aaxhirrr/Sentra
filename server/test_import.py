import traceback
import importlib.machinery as machinery
import types

loader = machinery.SourceFileLoader('mod', 'app/services/data_repository.py')
module = types.ModuleType('mod')
try:
    loader.exec_module(module)
    print('module import ok')
except Exception as exc:
    traceback.print_exc()
