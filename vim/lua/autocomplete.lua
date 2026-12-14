local has_minuet, minuet = pcall(require, 'minuet')
if not has_minuet then
  return
end

-- Ollama only rereads the prompt from its first change, so keep the start of
-- the prompt fixed while typing: move it 1000 characters at a time
local function trim_before(text)
  local extra = #text - 6000
  if extra <= 0 then
    return text
  end
  local from = math.ceil(extra / 1000) * 1000
  local newline = text:find('\n', from, true)
  return newline and text:sub(newline + 1) or vim.fn.strcharpart(text, from)
end

local function trim_after(text, before)
  local budget = 8000 - math.min(math.ceil(#before / 1000), 6) * 1000
  local cut = vim.fn.strcharpart(text, 0, budget)
  return #cut < #text and cut:match('^(.+)\n') or cut
end

local fim = require('minuet.config').default_fim_template

local whole_file_for_trim_functions = 1000000

local nanbeige_trained_filetypes = {
  'python', 'sh', 'bash', 'zsh', 'lua', 'html', 'css',
  'javascript', 'javascriptreact', 'typescript', 'typescriptreact',
}

local suggest_automatically = true
vim.keymap.set('n', '<leader>ta', function()
  suggest_automatically = not suggest_automatically
  print('Automatic suggestions ' .. (suggest_automatically and 'on' or 'off'))
end, {desc = 'Toggle automatic AI suggestions'})

minuet.setup({
  provider = 'openai_fim_compatible',
  n_completions = 1,
  context_window = whole_file_for_trim_functions,
  -- the first request after idle waits for Ollama to load the model
  request_timeout = 10,
  debounce = 300,
  throttle = 0,
  enable_predicates = { function() return suggest_automatically end },
  provider_options = {
    openai_fim_compatible = {
      name = 'Ollama',
      end_point = 'http://localhost:11434/v1/completions',
      model = 'nanbeige-fim',
      -- Ollama needs no key, but Minuet wants the name of some set env var
      api_key = 'TERM',
      template = {
        prompt = function(before, after, opts)
          return fim.prompt(trim_before(before), after, opts)
        end,
        suffix = function(before, after)
          return trim_after(after, before)
        end,
      },
      optional = {
        max_tokens = 128,
        temperature = 0.2,
        top_p = 0.9,
        stop = { '\n\n' },
      },
    },
  },
  virtualtext = {
    auto_trigger_ft = nanbeige_trained_filetypes,
    keymap = {
      next = '<C-l>', -- also requests a suggestion when none is showing
      accept = '<C-j>',
      dismiss = '<C-]>',
    },
  },
})

local not_code = { [''] = true, gitcommit = true, markdown = true, text = true }
local reading
local function prefill_ollama_cache()
  if vim.bo.buftype ~= '' or not_code[vim.bo.filetype] then
    return
  end
  local utils = require('minuet.utils')
  local context = utils.get_context(utils.make_cmp_context())
  local ollama = minuet.config.provider_options.openai_fim_compatible
  local template = ollama.template
  local request = vim.json.encode({
    model = ollama.model,
    prompt = template.prompt(context.lines_before, context.lines_after, context.opts),
    suffix = template.suffix(context.lines_before, context.lines_after, context.opts),
    max_tokens = 1,
  })
  if reading then
    reading:kill('sigterm')
  end
  reading = vim.system({
    'curl', '-s', '--max-time', '30', ollama.end_point,
    '-H', 'Content-Type: application/json', '-d', '@-',
  }, { stdin = request })
end

vim.api.nvim_create_autocmd('InsertEnter', {
  group = vim.api.nvim_create_augroup('MinuetReadAhead', { clear = true }),
  callback = vim.schedule_wrap(prefill_ollama_cache),
})
