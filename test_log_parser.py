#!/usr/bin/env python3
"""
Test script to demonstrate the log parser functionality.
"""

from log_parser import LogParser

# Sample log data from your example
sample_log = """(APIServer pid=2507398) INFO:     Application startup complete.
(APIServer pid=2507398) WARNING 09-15 17:12:29 [protocol.py:82] The following fields were present in the request but ignored: {'sampling_params'}
(APIServer pid=2507398) INFO 09-15 17:12:30 [chat_utils.py:538] Detected the chat template content format to be 'string'. You can set `--chat-template-content-format` to override this.
(APIServer pid=2507398) INFO 09-15 17:12:30 [logger.py:40] Received request chatcmpl-702937a3a481484eb3217ccbb1d72f62: prompt: '<|begin_of_text|><|start_header_id|>system<|end_header_id|>\\n\\nCutting Knowledge Date: December 2023\\nToday Date: 15 Sep 2025\\n\\n<|eot_id|><|start_header_id|>user<|end_header_id|>\\n\\nwho are you?<|eot_id|><|start_header_id|>assistant<|end_header_id|>\\n\\n', params: SamplingParams(n=1, presence_penalty=0.0, frequency_penalty=0.0, repetition_penalty=1.0, temperature=0.6, top_p=0.9, top_k=0, min_p=0.0, seed=None, stop=[], stop_token_ids=[], bad_words=[], include_stop_str_in_output=False, ignore_eos=False, max_tokens=131033, min_tokens=0, logprobs=None, prompt_logprobs=None, skip_special_tokens=True, spaces_between_special_tokens=True, truncate_prompt_tokens=None, guided_decoding=None, extra_args=None), prompt_token_ids: None, prompt_embeds shape: None, lora_request: None.
(APIServer pid=2507398) INFO 09-15 17:12:30 [async_llm.py:321] Added request chatcmpl-702937a3a481484eb3217ccbb1d72f62.
(EngineCore_DP0 pid=2509691) WARNING 09-15 17:12:30 [cudagraph_dispatcher.py:102] cudagraph dispatching keys are not initialized. No cudagraph will be used.
(APIServer pid=2507398) INFO 09-15 17:12:30 [logger.py:71] Generated response chatcmpl-702937a3a481484eb3217ccbb1d72f62: output: 'I\\'m an artificial intelligence model known as Llama. Llama stands for "Large Language Model Meta AI."', output_token_ids: [40, 2846, 459, 21075, 11478, 1646, 3967, 439, 445, 81101, 13, 445, 81101, 13656, 369, 330, 35353, 11688, 5008, 16197, 15592, 1210, 128009], finish_reason: stop
(APIServer pid=2507398) INFO:     127.0.0.1:43240 - "POST /v1/chat/completions HTTP/1.1" 200 OK
(APIServer pid=2507398) INFO 09-15 17:12:31 [loggers.py:123] Engine 000: Avg prompt throughput: 3.9 tokens/s, Avg generation throughput: 2.3 tokens/s, Running: 0 reqs, Waiting: 0 reqs, GPU KV cache usage: 0.0%, Prefix cache hit rate: 0.0%"""


def main():
    # Create parser instance
    parser = LogParser()
    
    # Parse the sample log
    pairs = parser.parse_log_content(sample_log)
    
    # Print detailed results
    print("🚀 Log Parser Test Results")
    print("=" * 80)
    
    if pairs:
        for i, pair in enumerate(pairs, 1):
            print(f"\nRequest-Response Pair #{i}")
            print("-" * 40)
            print(f"Request ID: {pair.request_id}")
            print(f"Timestamp: {pair.timestamp}")
            print(f"\nPrompt:")
            print(f"'{pair.prompt}'")
            print(f"\nResponse:")
            print(f"'{pair.response}'")
            print(f"\nToken Details:")
            print(f"  Token IDs: {pair.output_token_ids}")
            print(f"  Token Count: {len(pair.output_token_ids) if pair.output_token_ids else 'N/A'}")
            print(f"  Finish Reason: {pair.finish_reason}")
    else:
        print("No request-response pairs found in the log.")
    
    print(f"\nTotal pairs extracted: {len(pairs)}")


if __name__ == "__main__":
    main()
