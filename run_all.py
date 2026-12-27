"""Run the whole project in order: data -> SQL analysis -> Excel -> dashboard. Author: Abdirisak Omar"""
import runpy
for step in ["generate_data", "analyze", "build_excel", "build_dashboard"]:
    print(f"== {step}")
    runpy.run_path(f"src/{step}.py", run_name="__main__")
