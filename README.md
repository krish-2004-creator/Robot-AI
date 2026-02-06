# Robot AI 🤖

An intelligent file system robot powered by Google Gemini. Use natural language to manage your files.

## Features
- **Natural Language Control**: "Find all PDFs", "Create a folder named Logs", etc.
- **Interactive CLI**: Chat-like interface for multiple commands.
- **Safety Lock**: Prompts for confirmation before creating, moving, or deleting files.
- **Secure**: API keys are stored safely in a local `.env` file.

## Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/krish-2004-creator/Robot-AI.git
   cd Robot-AI
   ```

2. **Configure API Key**:
   - Get your API key from [OpenRouter](https://openrouter.ai/).
   - Create a file named `.env` in the root folder.
   - Add your key:
     ```env
     OPENROUTER_API_KEY=your_key_here
     ```

3. **Run the Robot**:
   - **Using Python**:
     ```bash
     pip install openai python-dotenv
     python src/agent.py
     ```
   - **Using Executable** (if built):
     Run `agent.exe` directly.

## Usage

### Interactive Mode
Run the agent without arguments to enter the CLI:
```bash
python src/agent.py
# or
.\agent.exe
```
Output:
```
--- Gemini Robot CLI ---
Type your command (or 'exit' to quit).
Robot > Find all text files in this folder
```

### One-Shot Command
Pass your command as an argument:
```bash
python src/agent.py "Find all python files"
```

## Contributing
The source code is located in the `src/` directory.
- `src/agent.py`: Main logic.
- `src/robot.bat`: Shortcut script for Windows.
