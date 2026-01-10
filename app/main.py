import pathlib

from app.utils.loader import load_flow
from app.execution.builder import build_execution_model
from app.codegen.fastapi import FastAPIGenerator


BASE_DIR = pathlib.Path(__file__).parent
flow_path = BASE_DIR / "dict_proccess_flow.yaml"

flow = load_flow(flow_path)
exec_model = build_execution_model(flow)

generator = FastAPIGenerator()
code = generator.generate(exec_model)

with open("output.py", "w") as f:
    f.write(code)

print("Generated output.py")
