# VLLM Server Log Parser

This Python script extracts received request prompts and generated responses from LLM API server logs. It matches requests with their corresponding responses using request IDs and provides structured output.

## Features

- **Parse Log Files**: Extract prompt-response pairs from log files
- **Match by Request ID**: Automatically matches requests with their responses
- **Multiple Output Formats**: Console output, detailed view, JSON export
- **String Unescaping**: Properly handles escaped strings in log format
- **Token Analysis**: Extracts token IDs and counts from responses

## Usage
### Prequiste
1. install vllm 0.10.2
`uv pip install vllm==0.10.2 --torch-backend=auto`
2. start vllm server with `--enable-log-outputs --enable-log-requests` to get logs, for example:
```
vllm serve meta-llama/Llama-3.2-1B-Instruct --tensor-parallel-size  1          --gpu-memory-utilization 0.92     --enable-auto-tool-choice --tool-call-parser llama3_json  --max-num-seqs 50 --enforce-eager  --enable-log-outputs --enable-log-requests | tee example_server.log
```
3. Send query to vllm endpoint and vllm will automatically log the input & output.

### Command Line Interface

```bash
# Parse a log file and show summary
python log_parser.py example_server.log

# Show detailed output for all pairs
python log_parser.py example_server.log --detailed

# Export to JSON
python log_parser.py example_server.log --output extracted_data.json

# Read from stdin
cat example_server.log | python log_parser.py - --detailed

# Show only summary (no sample data)
python log_parser.py example_server.log --summary-only
```

### Python API

```python
from log_parser import LogParser

# Create parser instance
parser = LogParser()

# Parse log file
pairs = parser.parse_log_file("path/to/example_server.log")

# Or parse log content directly
log_content = "..."
pairs = parser.parse_log_content(log_content)

# Export to JSON
parser.export_to_json(pairs, "output.json")

# Print summary
parser.print_summary(pairs)

# Print detailed output
parser.print_detailed_output(pairs)
```

## Expected Log Format

The parser expects log entries in this format:

### Request Entry
```
(APIServer pid=XXXXX) INFO MM-DD HH:MM:SS [logger.py:XX] Received request chatcmpl-XXXXXX: prompt: 'PROMPT_TEXT', params: ...
```

### Response Entry
```
(APIServer pid=XXXXX) INFO MM-DD HH:MM:SS [logger.py:XX] Generated response chatcmpl-XXXXXX: output: 'RESPONSE_TEXT', output_token_ids: [TOKEN_IDS], finish_reason: REASON
```

## Output Structure

Each extracted pair contains:

- **request_id**: Unique identifier (e.g., `chatcmpl-702937a3a481484eb3217ccbb1d72f62`)
- **timestamp**: When the request was received
- **prompt**: The full prompt sent to the model
- **response**: The generated response text
- **output_token_ids**: List of token IDs in the response
- **finish_reason**: How the generation ended (e.g., "stop")

## Example Output

```json
[
  {
    "request_id": "chatcmpl-702937a3a481484eb3217ccbb1d72f62",
    "timestamp": "09-15 17:12:30",
    "prompt": "<|begin_of_text|>...",
    "response": "I'm an artificial intelligence model...",
    "output_token_ids": [40, 2846, 459, ...],
    "finish_reason": "stop"
  }
]
```

## Test Script

Run the test script to see the parser in action with sample data:

```bash
python test_log_parser.py
```

## Requirements

- Python 3.7+
- Standard library only (no external dependencies)

## Error Handling

The script handles:
- Missing request or response entries
- Malformed log entries
- File not found errors
- JSON parsing errors for token IDs
- String unescaping for special characters

If a request doesn't have a matching response (or vice versa), it will be ignored in the output.
