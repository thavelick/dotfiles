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

-- HTML files: 2-space indentation with spaces
vim.api.nvim_create_autocmd('FileType', {
  pattern = 'html',
  callback = function()
    vim.bo.shiftwidth = 2
    vim.bo.tabstop = 2
    vim.bo.softtabstop = 2
    vim.bo.expandtab = true
  end,
})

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

require('autocomplete')
