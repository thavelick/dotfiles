-- If packer plugins aren't installed yet, load minimal config and return
local packer_path = vim.fn.expand("~/.local/share/nvim/site/pack/packer/start/packer.nvim")
if not vim.loop.fs_stat(packer_path) then
  -- Minimal config for first run before PackerSync
  vim.o.spell = true
  vim.o.spelllang = 'en_us'
  vim.opt.colorcolumn = '100'
  vim.wo.number = true
  vim.wo.relativenumber = true
  return
end

-- Enable spell checking
vim.o.spell = true
vim.o.spelllang = 'en_us'

-- Create color column at column 100
vim.opt.colorcolumn = '100'
vim.cmd[[highlight ColorColumn guibg=grey]]

-- set the leader key to space
vim.g.mapleader = ' '
vim.g.maplocalleader = ' '

require('packer').startup(function(use)
  use {'ThePrimeagen/harpoon', branch = 'harpoon2', requires = 'nvim-lua/plenary.nvim'}
  use 'dense-analysis/ale'
  use 'folke/which-key.nvim'
  use 'neovim/nvim-lspconfig'
  use {'nvim-telescope/telescope.nvim', requires = 'nvim-lua/plenary.nvim'}
  use 'tpope/vim-commentary'
  use 'tpope/vim-sleuth'
  use 'wbthomason/packer.nvim'
  use {'folke/tokyonight.nvim', tag = 'v2.2.0'}
  use 'jdonaldson/vaxe'
  use 'folke/snacks.nvim'
  use {'coder/claudecode.nvim', requires = 'folke/snacks.nvim'}
  use 'milanglacier/minuet-ai.nvim'
end)

-- Key timeout
vim.o.timeoutlen = 50

-- enable line numbers
vim.wo.number = true
vim.wo.relativenumber = true

-- disable the arrow keys so I actually learn to use hjkl
vim.api.nvim_set_keymap('n', '<up>', '<nop>', { noremap = true, silent = true })
vim.api.nvim_set_keymap('n', '<down>', '<nop>', { noremap = true, silent = true })
vim.api.nvim_set_keymap('n', '<left>', '<nop>', { noremap = true, silent = true })
vim.api.nvim_set_keymap('n', '<right>', '<nop>', { noremap = true, silent = true })

vim.api.nvim_set_keymap('v', '<up>', '<nop>', { noremap = true, silent = true })
vim.api.nvim_set_keymap('v', '<down>', '<nop>', { noremap = true, silent = true })
vim.api.nvim_set_keymap('v', '<left>', '<nop>', { noremap = true, silent = true })
vim.api.nvim_set_keymap('v', '<right>', '<nop>', { noremap = true, silent = true })

vim.api.nvim_set_keymap('i', '<up>', '<nop>', { noremap = true, silent = true })
vim.api.nvim_set_keymap('i', '<down>', '<nop>', { noremap = true, silent = true })
vim.api.nvim_set_keymap('i', '<left>', '<nop>', { noremap = true, silent = true })
vim.api.nvim_set_keymap('i', '<right>', '<nop>', { noremap = true, silent = true })

-- replace [ ] with [x] on the current line when pressing <leader>xx

vim.api.nvim_set_keymap('n', '<leader>xx', '0:s/\\[ \\]/[x]/<cr>:nohlsearch<cr>:ccl<cr>', { noremap = true, silent = true })

-- map escape in normal mode to clear search highlights and close the quickfix window
vim.api.nvim_set_keymap('n', '<esc>', ':nohlsearch<cr>:ccl<cr>', { noremap = true, silent = true })

-- Configure which-key
local which_key = require('which-key')
which_key.setup({})

-- disable the arrow keys so I actually learn to use hjkl
for _, key in ipairs({'<up>', '<down>', '<left>', '<right>'}) do
  vim.keymap.set({'n', 'v', 'i'}, key, '<nop>', {noremap = true, silent = true})
end

-- touch a file in the current directory
local function touch_file()
  print('Touching a file')
  local file = vim.fn.input('File to touch: ')
  if file == '' then
    return
  end
  vim.fn.system('touch ' .. file)
end
vim.keymap.set('n', '<leader>tf', touch_file, {desc = 'Touch a file'})
vim.keymap.set('n', '<leader>tc', '<cmd>tabclose<cr>', {desc = 'Close tab'})

-- reload my vim config from any buffer
vim.keymap.set('n', '<f4>', ":source $MYVIMRC<cr>", {desc = 'Reload vim config'})
-- map escape in normal mode to clear search highlights and close the quickfix window
vim.keymap.set('n', '<esc>', ':nohlsearch<cr>:ccl<cr>')
-- run make test
vim.keymap.set('n', '<leader>mt', ':make test<cr>', {desc = 'Run make test'})
-- vertical split, then focus the new window
vim.keymap.set('n', '<leader>wv', ':vsp<cr><c-w>l', {desc = 'Vertical split (with focus)'})

-- insert comment with ai!
vim.keymap.set('i', '<leader>aa', 'ai! ', {desc = 'Insert ai! comment'})


-- Telescope configuration
local telescope_builtin = require('telescope.builtin')
vim.keymap.set('n', '<leader>ff', telescope_builtin.find_files, {desc = 'Find files'})
vim.keymap.set('n', '<leader>fs', telescope_builtin.lsp_document_symbols, {desc = 'Find symbols in current document'})
vim.keymap.set('n', '<leader>fg', telescope_builtin.live_grep, {desc = 'Grep files'})
vim.keymap.set('n', '<leader>fb', telescope_builtin.buffers, {desc = 'List buffers'})
vim.keymap.set('n', '<leader>fh', telescope_builtin.help_tags, {desc = 'Find help tags'})

-- Set colorscheme
vim.cmd('colorscheme tokyonight')

-- Adjust Normal and ColorColumn highlights
vim.cmd([[highlight Normal ctermbg=NONE guibg=NONE]])
vim.cmd([[highlight ColorColumn ctermbg=grey]])

-- Clipboard configuration
vim.o.clipboard = 'unnamedplus'

-- ALE linters and fixers configuration
vim.g.ale_linters = {
  html = {'tidy'},
  python = {'ruff'}
}
vim.g.ale_fixers = { python = {'ruff', 'ruff_format'} }
vim.g.ale_fix_on_save = 1

-- Function to trim trailing whitespace
function _G.trim_whitespace()
  local l = vim.fn.line(".")
  local c = vim.fn.col(".")
  vim.cmd([[ %s/\s\+$//e ]])
  vim.fn.cursor(l, c)
end

-- Autocommand to trim whitespace before saving
vim.cmd([[autocmd BufWritePre * lua _G.trim_whitespace()]])

-- Silently handle files that change on disk: reload if unmodified, keep our
-- edits if modified. Suppresses the W12 prompt entirely.
vim.o.autoread = true
vim.api.nvim_create_autocmd('FileChangedShell', {
  pattern = '*',
  callback = function()
    vim.v.fcs_choice = vim.bo.modified and '' or 'reload'
  end,
})

-- highlight all search matches
vim.o.hlsearch = true

-- wrap long lines at word boundaries instead of mid-word
vim.o.linebreak = true

-- Setup language servers with new vim.lsp.config API (nvim 0.11+)
vim.lsp.config.lua_ls = {
  settings = {
    Lua = {
      diagnostics = {
        globals = { 'vim', 'require', 'use'},
      },
    },
  }
}

local function setup_lsp_keymaps(bufnr)
  vim.keymap.set("n", "K", vim.lsp.buf.hover, { buffer = bufnr, desc = "Show hover documentation"})
  vim.keymap.set("n", "gd", vim.lsp.buf.definition, { buffer = bufnr, desc = "Go to definition"})
  vim.keymap.set("n", "gi", vim.lsp.buf.implementation, { buffer = bufnr, desc = "Go to implementation"})
  vim.keymap.set("n", "gr", vim.lsp.buf.references, { buffer = bufnr, desc = "Show references"})
  vim.keymap.set("n", "<leader>df", vim.diagnostic.goto_next, { buffer = bufnr, desc = "Go to next diagnostic"})
  vim.keymap.set("n", "<leader>db", vim.diagnostic.goto_prev, { buffer = bufnr, desc = "Go to previous diagnostic"})
  vim.keymap.set("n", "<leader>dl", vim.diagnostic.setloclist, { buffer = bufnr, desc = "Show diagnostics in loclist"})
  vim.keymap.set("n", "<leader>r", vim.lsp.buf.rename, { buffer = bufnr, desc = "Rename symbol"})
end

vim.api.nvim_create_autocmd('LspAttach', {
  callback = function(args)
    setup_lsp_keymaps(args.buf)
  end,
})

vim.lsp.enable('clangd')
vim.lsp.enable('pyright')
vim.lsp.enable('esbonio')
vim.lsp.enable('ts_ls')
vim.lsp.enable('lua_ls')

-- Harpoon configuration
local harpoon = require("harpoon")

harpoon:setup()

vim.keymap.set("n", "<leader>a", function() harpoon:list():append() end, { desc = "Add current file to Harpoon list" })
vim.keymap.set("n", "<C-h>", function() harpoon.ui:toggle_quick_menu(harpoon:list()) end)

vim.keymap.set("n", "<C-t>", function() harpoon:list():select(1) end)
vim.keymap.set("n", "<C-n>", function() harpoon:list():select(2) end)
vim.keymap.set("n", "<C-s>", function() harpoon:list():select(3) end)
vim.keymap.set("n", "<C-e>", function() harpoon:list():select(4) end)

-- Toggle previous & next buffers stored within Harpoon list
vim.keymap.set("n", "<C-S-P>", function() harpoon:list():prev() end)
vim.keymap.set("n", "<C-S-N>", function() harpoon:list():next() end)

-- Claude Code configuration
require("claudecode").setup({
  terminal_cmd = "~/.claude/local/claude",
  terminal = {
    provider = "external",
    provider_opts = {
      external_terminal_cmd = "foot -e %s",
    },
  },
})

-- Claude Code keymaps
vim.keymap.set("n", "<leader>cc", "<cmd>ClaudeCode<cr>", { desc = "Toggle Claude" })
vim.keymap.set("n", "<leader>cf", "<cmd>ClaudeCodeFocus<cr>", { desc = "Focus Claude" })
vim.keymap.set("n", "<leader>cr", "<cmd>ClaudeCode --resume<cr>", { desc = "Resume Claude" })
vim.keymap.set("n", "<leader>cC", "<cmd>ClaudeCode --continue<cr>", { desc = "Continue Claude" })
vim.keymap.set("n", "<leader>cm", "<cmd>ClaudeCodeSelectModel<cr>", { desc = "Select Claude model" })
vim.keymap.set("n", "<leader>cb", "<cmd>ClaudeCodeAdd %<cr>", { desc = "Add current buffer" })
vim.keymap.set("v", "<leader>cs", "<cmd>ClaudeCodeSend<cr>", { desc = "Send to Claude" })
vim.keymap.set("n", "<leader>ca", "<cmd>ClaudeCodeDiffAccept<cr>", { desc = "Accept diff" })
vim.keymap.set("n", "<leader>cd", "<cmd>ClaudeCodeDiffDeny<cr>", { desc = "Deny diff" })

-- Code review keymaps (implementation in vim/lua/review.lua)
local review = require('review')
vim.keymap.set('n', '<leader>rr', review.vs_head, {desc = 'Review working tree vs HEAD'})
vim.keymap.set('n', '<leader>rR', review.vs_merge_base, {desc = 'Review vs merge-base with main'})

-- AI completion from a local Ollama model: nanbeige-fim, trained in
-- ~/Projects/nanbeige-fim, or qwen3-minuet, created by vim/minuet-model.sh
local has_minuet, minuet = pcall(require, 'minuet')
if has_minuet then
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

  local suggest_automatically = true
  vim.keymap.set('n', '<leader>ta', function()
    suggest_automatically = not suggest_automatically
    print('Automatic suggestions ' .. (suggest_automatically and 'on' or 'off'))
  end, {desc = 'Toggle automatic AI suggestions'})

  minuet.setup({
    provider = 'openai_fim_compatible',
    n_completions = 1,
    -- big enough to hand trim_before and trim_after the whole file
    context_window = 1000000,
    -- the first request after idle waits for Ollama to load the model
    request_timeout = 10,
    -- suggest after a short pause in typing, unless <leader>ta turned it off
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
          -- without this it carries on past the code you wanted
          stop = { '\n\n' },
        },
      },
    },
    virtualtext = {
      -- the languages nanbeige-fim was trained on; <C-l> works in any file
      auto_trigger_ft = {
        'python', 'sh', 'bash', 'zsh', 'lua', 'html', 'css',
        'javascript', 'javascriptreact', 'typescript', 'typescriptreact',
      },
      keymap = {
        next = '<C-l>', -- also requests a suggestion when none is showing
        accept = '<C-j>',
        dismiss = '<C-]>',
      },
    },
  })

  -- Have Ollama read the code around the cursor on entering insert mode, so
  -- the first suggestion doesn't wait for it
  local not_code = { [''] = true, gitcommit = true, markdown = true, text = true }
  local reading
  vim.api.nvim_create_autocmd('InsertEnter', {
    group = vim.api.nvim_create_augroup('MinuetReadAhead', { clear = true }),
    callback = vim.schedule_wrap(function()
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
    end),
  })
end
