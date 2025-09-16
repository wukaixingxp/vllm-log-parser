#!/usr/bin/env python3
"""
Log Parser for LLM API Server Logs

This script extracts received request prompts and generated responses from API server logs.
It matches requests and responses by their request IDs and provides structured output.
"""

import re
import json
import argparse
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict


@dataclass
class RequestResponse:
    """Data structure to hold a matched request and response pair."""
    request_id: str
    timestamp: str
    prompt: str
    response: str
    output_token_ids: Optional[List[int]] = None
    finish_reason: Optional[str] = None


class LogParser:
    """Parser for LLM API server logs."""
    
    def __init__(self):
        # Regex patterns for parsing log entries (handle flexible spacing and quote types)
        self.request_pattern = re.compile(
            r'\(APIServer pid=\d+\) INFO (\d{2}-\d{2} \d{2}:\d{2}:\d{2}) '
            r'\[logger\.py:\d+\]\s*Received request (chatcmpl-[a-f0-9]+): '
            r'prompt: [\'\"](.*?)[\'\"],\s*params:'
        )
        
        self.response_pattern = re.compile(
            r'\(APIServer pid=\d+\) INFO (\d{2}-\d{2} \d{2}:\d{2}:\d{2}) '
            r'\[logger\.py:\d+\]\s*Generated response (chatcmpl-[a-f0-9]+): '
            r'output: [\'\"](.*?)[\'\"],\s*output_token_ids: (\[.*?\]),\s*finish_reason: (\w+)'
        )

    def parse_log_file(self, file_path: str) -> List[RequestResponse]:
        """Parse a log file and extract request-response pairs."""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return self.parse_log_content(content)

    def parse_log_content(self, content: str) -> List[RequestResponse]:
        """Parse log content and extract request-response pairs."""
        # Strip ANSI color codes first
        cleaned_content = self._strip_ansi_codes(content)
        
        # Preprocess content to handle multi-line log entries
        normalized_content = self._normalize_multiline_logs(cleaned_content)
        
        requests = self._extract_requests(normalized_content)
        responses = self._extract_responses(normalized_content)
        
        # Match requests with responses by request ID
        matched_pairs = []
        for request_id, request_data in requests.items():
            if request_id in responses:
                response_data = responses[request_id]
                pair = RequestResponse(
                    request_id=request_id,
                    timestamp=request_data['timestamp'],
                    prompt=request_data['prompt'],
                    response=response_data['output'],
                    output_token_ids=response_data['output_token_ids'],
                    finish_reason=response_data['finish_reason']
                )
                matched_pairs.append(pair)
        
        return matched_pairs

    def _extract_requests(self, content: str) -> Dict[str, Dict]:
        """Extract all request entries from log content."""
        requests = {}
        
        for match in self.request_pattern.finditer(content):
            timestamp, request_id, prompt = match.groups()
            
            # Unescape the prompt string
            prompt = self._unescape_string(prompt)
            
            requests[request_id] = {
                'timestamp': timestamp,
                'prompt': prompt
            }
        
        return requests

    def _extract_responses(self, content: str) -> Dict[str, Dict]:
        """Extract all response entries from log content."""
        responses = {}
        
        for match in self.response_pattern.finditer(content):
            timestamp, request_id, output, token_ids_str, finish_reason = match.groups()
            
            # Unescape the output string
            output = self._unescape_string(output)
            
            # Parse token IDs
            try:
                output_token_ids = json.loads(token_ids_str)
            except json.JSONDecodeError:
                output_token_ids = None
            
            responses[request_id] = {
                'timestamp': timestamp,
                'output': output,
                'output_token_ids': output_token_ids,
                'finish_reason': finish_reason
            }
        
        return responses

    def _strip_ansi_codes(self, content: str) -> str:
        """Strip ANSI color codes from log content."""
        # Pattern to match ANSI escape sequences
        ansi_pattern = re.compile(r'\x1b\[[0-9;]*m')
        return ansi_pattern.sub('', content)

    def _normalize_multiline_logs(self, content: str) -> str:
        """Normalize multi-line log entries by joining continuation lines."""
        lines = content.split('\n')
        normalized_lines = []
        
        # Pattern to identify the start of a new log entry
        log_entry_pattern = re.compile(r'^\([^)]+\s+pid=\d+\)')
        
        current_line = ""
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if this is the start of a new log entry
            if log_entry_pattern.match(line):
                # If we have a current line, add it to normalized_lines
                if current_line:
                    normalized_lines.append(current_line)
                # Start a new log entry
                current_line = line
            else:
                # This is a continuation line, append it to current_line
                if current_line:
                    current_line += line
        
        # Don't forget the last line
        if current_line:
            normalized_lines.append(current_line)
        
        return '\n'.join(normalized_lines)

    def _unescape_string(self, s: str) -> str:
        """Unescape string literals from log format."""
        # Handle common escape sequences
        s = s.replace("\\'", "'")
        s = s.replace('\\"', '"')
        s = s.replace('\\n', '\n')
        s = s.replace('\\t', '\t')
        s = s.replace('\\r', '\r')
        s = s.replace('\\\\', '\\')
        return s

    def export_to_json(self, pairs: List[RequestResponse], output_file: str):
        """Export parsed data to JSON file."""
        data = [asdict(pair) for pair in pairs]
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def print_summary(self, pairs: List[RequestResponse]):
        """Print a summary of parsed data."""
        print(f"\n📊 Parsing Summary")
        print(f"{'='*50}")
        print(f"Total request-response pairs found: {len(pairs)}")
        
        if pairs:
            print(f"\n🔍 Sample Data:")
            print(f"{'='*50}")
            
            for i, pair in enumerate(pairs[:3], 1):  # Show first 3 pairs
                print(f"\nPair {i}:")
                print(f"  Request ID: {pair.request_id}")
                print(f"  Timestamp: {pair.timestamp}")
                print(f"  Prompt (first 100 chars): {pair.prompt[:100]}...")
                print(f"  Response: {pair.response}")
                print(f"  Token Count: {len(pair.output_token_ids) if pair.output_token_ids else 'N/A'}")
                print(f"  Finish Reason: {pair.finish_reason}")
                
            if len(pairs) > 3:
                print(f"\n... and {len(pairs) - 3} more pairs")

    def print_detailed_output(self, pairs: List[RequestResponse]):
        """Print detailed output for all pairs."""
        for i, pair in enumerate(pairs, 1):
            print(f"\n{'='*80}")
            print(f"Request-Response Pair #{i}")
            print(f"{'='*80}")
            print(f"Request ID: {pair.request_id}")
            print(f"Timestamp: {pair.timestamp}")
            print(f"\nPrompt:")
            print(f"{'-'*40}")
            print(pair.prompt)
            print(f"\nResponse:")
            print(f"{'-'*40}")
            print(pair.response)
            print(f"\nMetadata:")
            print(f"  Output Token IDs: {pair.output_token_ids}")
            print(f"  Token Count: {len(pair.output_token_ids) if pair.output_token_ids else 'N/A'}")
            print(f"  Finish Reason: {pair.finish_reason}")


def main():
    parser = argparse.ArgumentParser(
        description="Extract prompts and responses from LLM API server logs"
    )
    parser.add_argument(
        "input", 
        help="Input log file path or '-' to read from stdin"
    )
    parser.add_argument(
        "-o", "--output", 
        help="Output JSON file path (optional)"
    )
    parser.add_argument(
        "-d", "--detailed", 
        action="store_true",
        help="Show detailed output for all pairs"
    )
    parser.add_argument(
        "-s", "--summary-only", 
        action="store_true",
        help="Show only summary (no detailed output)"
    )
    
    args = parser.parse_args()
    
    log_parser = LogParser()
    
    # Read input
    if args.input == "-":
        import sys
        content = sys.stdin.read()
        pairs = log_parser.parse_log_content(content)
    else:
        pairs = log_parser.parse_log_file(args.input)
    
    # Output results
    if not args.summary_only:
        if args.detailed:
            log_parser.print_detailed_output(pairs)
        else:
            log_parser.print_summary(pairs)
    
    # Export to JSON if requested
    if args.output:
        log_parser.export_to_json(pairs, args.output)
        print(f"\n💾 Data exported to: {args.output}")
    
    return len(pairs)


if __name__ == "__main__":
    try:
        count = main()
        exit(0 if count > 0 else 1)
    except FileNotFoundError as e:
        print(f"❌ Error: File not found - {e}")
        exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        exit(1)
