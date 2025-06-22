"""Python decorators for wrapping functions with additional functionality.
"""

import importlib
import pkgutil

# automatically import callables from all modules in the current package
package = __name__

# iterate through all modules in the current package
for _, module_name, _ in pkgutil.iter_modules(__path__, package + "."):
    module = importlib.import_module(module_name)
    for attribute_name in dir(module):
        attribute = getattr(module, attribute_name)
        if callable(attribute):
            # add each function from the module to the globals
            globals()[attribute_name] = attribute
