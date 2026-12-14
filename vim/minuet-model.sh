#!/bin/sh
# Create the Ollama model that minuet-ai.nvim uses (see init.lua)
set -e

base=qwen3-coder:30b
ollama pull "$base"

modelfile=$(mktemp)
trap 'rm -f "$modelfile"' EXIT

# Build from the weights file, not the model name: the model's own chat
# formatting would wrap completions in markdown fences
ollama show --modelfile "$base" | grep '^FROM /' > "$modelfile"
cat >> "$modelfile" <<'EOF'
TEMPLATE """{{ if .Suffix }}<|fim_prefix|>{{ .Prompt }}<|fim_suffix|>{{ .Suffix }}<|fim_middle|>{{ else }}{{ .Prompt }}{{ end }}"""
PARAMETER num_ctx 8192
PARAMETER stop <|im_end|>
PARAMETER stop <|endoftext|>
PARAMETER stop <|fim_pad|>
PARAMETER stop <|file_sep|>
EOF

ollama create qwen3-minuet -f "$modelfile"
