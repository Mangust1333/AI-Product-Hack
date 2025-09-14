import openai
import json
import subprocess
import sys
import os

YANDEX_API_KEY = os.getenv("YANDEX_API_KEY")
FOLDER_ID = os.getenv("FOLDER_ID")

client = openai.OpenAI(
    api_key=YANDEX_API_KEY,
    base_url="https://llm.api.cloud.yandex.net/v1"
)


def pylint_check(file_path: str) -> str:
    """Provide python code analysis by given file path and output report with codestyle errors."""
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pylint', '-sn', file_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout.strip() or result.stderr.strip()
        if not output:
            output = "No output from pylint."
        return output
    except Exception as e:
        return f"Error running pylint: {str(e)}"
    
def run_conversation(user_input):
    selected_model = f"gpt://{FOLDER_ID}/yandexgpt/rc"

    tools = [
        {
            "type": "function",
            "function": {
                "name": "PyLintCheckTool",
                "description": "Provide python code analysis by given file path and output report with codestyle errors.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "Path to python code file"
                        }
                    },
                    "required": ["file_path"]
                }
            }
        }
    ]

    response = client.chat.completions.create(
        model=selected_model,
        messages=[
            {
                "role": "system",
                "content": """You are an expert instructor in programming and software engineering.  
                Your task is to analyze a student project and provide structured feedback.
                You will be given a project structure as plain file paths and tools that can be used to get mistakes report in file's code.
                You should use these tools to give a good feedback.
                Give comments ONLY based on the analyzer's report, don't make up comments if they don't actually exist.
                
                Output format requirement:
                - The output must be a single valid JSON object.
                - No explanations, no text outside of JSON.

                JSON structure:
                {
                    "<file_path>": 
                    {
                        "line": <line_number>,
                        "comment": "<feedback in Russian>"
                    },
                    ...
                }

                Rules:
                1. "files" contains comments linked to specific files.  
                - "file_path" is the path from given in [PROJECT SCTRUCTURE] block.  
                - "line" is the approximate line number (0 if applies to the whole file).  
                - "comment" is a short, constructive comment in Russian. 
                2. When evaluating, rely on generally accepted practices and standards for codestyle.  
                3. Provide both functional issues and style-related remarks based on best practices for project's programming language and also checklist of evaluation criteria. 
                4. Do not provide complete code rewrites or ready solutions.  
                5. The output must be strictly valid JSON with UTF-8 encoded Russian text."""
            },
            {"role": "user", "content": user_input}
        ],
        tool_choice="auto",
        tools=tools
    )

    message = response.choices[0].message

    if message.tool_calls:
        print("Have tool calls:", message.tool_calls)
        new_messages = [
            {"role": "user", "content": user_input},
            message
        ]

        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            if function_name == "PyLintCheckTool":
                function_response = pylint_check(function_args.get("file_path"))
                new_messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": function_response,
                })

        print(new_messages[-1])
        second_response = client.chat.completions.create(
            model=selected_model,
            messages=new_messages,
            tools=tools
        )
        print(second_response.choices[0].message.tool_calls)
        return second_response.choices[0].message.content

    return message.content
