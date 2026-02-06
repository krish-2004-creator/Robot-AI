import os
import shutil
import json
import argparse
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# SETUP: Use your OpenRouter Key
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
FREE_MODEL = "google/gemini-2.0-flash-lite-001"

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

def get_confirmation(action, target):
    """Pauses execution to ask the user for permission."""
    print(f"\n[SAFETY LOCK] Action: {action.upper()} | Target: {target}")
    confirm = input("Confirm action? (y/n): ").strip().lower()
    return confirm == 'y'

def list_files_in_cmd(directory):
    """Lists files without emojis."""
    print(f"\n--- Directory Contents: {directory} ---")
    try:
        items = os.listdir(directory)
        if not items:
            print("[Folder is empty]")
        for item in items:
            # Indicator for folders vs files using simple text
            type_label = "[DIR] " if os.path.isdir(os.path.join(directory, item)) else "[FILE]"
            print(f"{type_label} {item}")
    except Exception as e:
        print(f"List error: {e}")
    print("------------------------------------------\n")

def execute_action(command):
    try:
        data = json.loads(command)
        action = data.get("action")
        path = data.get("path")
        
        if action == "find":
            if not path:
                path = "."
            
            # Fix: Treat "C:" as "C:\" (Root) instead of CWD
            if len(path) == 2 and path[1] == ':' and path[0].isalpha():
                path = path + "\\"
            ext = data.get("extension", "")
            found = []
            for root, _, files in os.walk(path):
                for f in files:
                    if f.endswith(ext):
                        found.append(os.path.join(root, f))
            print(f"FINISHED: Found {len(found)} results.")
            for f in found: print(f"Found: {f}")
            return found

        elif action == "create_folder":
            if not get_confirmation("CREATE FOLDER", path):
                print("Aborted.")
                return
            os.makedirs(path, exist_ok=True)
            print(f"DONE: Folder created at {path}")
            # Fix: Handle relative paths correctly for listing
            list_dir = os.path.dirname(os.path.abspath(path))
            list_files_in_cmd(list_dir)

        elif action == "move":
            source_list = data.get("source")
            target = data.get("target")
            
            if not get_confirmation("MOVE", f"{len(source_list)} files to {target}"):
                print("Aborted.")
                return

            os.makedirs(target, exist_ok=True)
            for f in source_list:
                shutil.move(f, os.path.join(target, os.path.basename(f)))
            print(f"DONE: Files moved successfully.")
            list_files_in_cmd(target)

        elif action == "delete":
            if not get_confirmation("DELETE", path):
                print("Aborted.")
                return
                
            parent = os.path.dirname(path)
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
            print(f"DONE: Deleted {path}")
            list_files_in_cmd(parent)

    except Exception as e:
        print(f"SYSTEM ERROR: {e}")

def main():
    parser = argparse.ArgumentParser(description="AI File System Robot")
    parser.add_argument("query", type=str, nargs="?", help="Instruction for the robot (optional)")
    args = parser.parse_args()

    system_prompt = (
        "You are a file system robot. Respond ONLY with JSON. "
        "Actions: 'find' (requires path, optional extension), 'create_folder' (requires path), "
        "move' (requires source list, target), 'delete' (requires path). "
        "For 'move', 'source' must be a LIST of file paths."
    )

    def process_query(user_query):
        try:
            response = client.chat.completions.create(
                model=FREE_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_query}
                ]
            )
            ai_json = response.choices[0].message.content.strip().replace("```json", "").replace("```", "")
            execute_action(ai_json)
        except Exception as e:
            print(f"API ERROR: {e}")

    # Interactive Mode
    if not args.query:
        print("--- Gemini Robot CLI ---")
        print("Type your command (or 'exit' to quit).")
        while True:
            try:
                user_input = input("\nRobot > ").strip()
                if user_input.lower() in ["exit", "quit"]:
                    print("Goodbye!")
                    break
                if not user_input:
                    continue
                process_query(user_input)
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
    else:
        # One-shot Mode
        process_query(args.query)

if __name__ == "__main__":
    main()
