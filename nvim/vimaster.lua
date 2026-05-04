-- vimaster.lua — Neovim plugin
-- Logs each tracked vim motion to ~/.vimaster/events.log
-- so the vimaster TUI can count them and drive the learning curriculum.
--
-- Install: symlink this file into ~/.config/nvim/lua/vimaster.lua
-- Then add `require("vimaster")` to your init.lua or a LazyVim extra.

local M = {}

local log_path = vim.fn.expand("~/.vimaster/events.log")

local function ensure_log_dir()
  local dir = vim.fn.fnamemodify(log_path, ":h")
  if vim.fn.isdirectory(dir) == 0 then
    vim.fn.mkdir(dir, "p")
  end
end

local function record(name)
  local f = io.open(log_path, "a")
  if f then
    f:write(name .. "\n")
    f:close()
  end
end

function M.setup()
  ensure_log_dir()

  -- Single-key normal mode motions
  -- expr = true: the function returns the key string to execute, so the
  -- original motion still works normally (counts, operators, etc.)
  local single_keys = {
    "h", "l", "j", "k",
    "w", "b", "e",
    "p", "u", "x",
    "n", "N",
    "o", "O", "A", "G",
    "/", "%", "{", "}",
  }
  for _, key in ipairs(single_keys) do
    vim.keymap.set("n", key, function()
      record(key)
      return key
    end, { expr = true, noremap = true, silent = true })
  end

  -- $ and 0 need explicit mapping (special chars)
  vim.keymap.set("n", "0", function()
    record("0"); return "0"
  end, { expr = true, noremap = true, silent = true })

  vim.keymap.set("n", "$", function()
    record("$"); return "$"
  end, { expr = true, noremap = true, silent = true })

  -- Two-key sequences in normal mode
  local sequences = {
    { name = "gg", keys = "gg" },
    { name = "dd", keys = "dd" },
    { name = "yy", keys = "yy" },
    { name = "dw", keys = "dw" },
    { name = "cw", keys = "cw" },
  }
  for _, seq in ipairs(sequences) do
    vim.keymap.set("n", seq.keys, function()
      record(seq.name)
      return seq.keys
    end, { expr = true, noremap = true, silent = true })
  end

  -- Ctrl combos
  vim.keymap.set("n", "<C-d>", function()
    record("ctrl-d"); return "<C-d>"
  end, { expr = true, noremap = true, silent = true })

  vim.keymap.set("n", "<C-u>", function()
    record("ctrl-u"); return "<C-u>"
  end, { expr = true, noremap = true, silent = true })

  -- f + char: log "f" on the f keypress; the follow-up char is not tracked
  vim.keymap.set("n", "f", function()
    record("f"); return "f"
  end, { expr = true, noremap = true, silent = true })
end

-- Auto-setup when required directly (require("vimaster"))
M.setup()

return M
