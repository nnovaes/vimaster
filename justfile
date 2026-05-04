venv := ".venv"
python := venv + "/bin/python"
pip := venv + "/bin/pip"

# Set up venv and install dependencies
install:
    python3 -m venv {{venv}}
    {{pip}} install -e ".[dev]"
    @echo "Done. Run: just run"

# Run the vimaster TUI
run:
    {{venv}}/bin/vimaster

# Show all-time motion stats
stats:
    {{venv}}/bin/vimaster stats

# Reset all progress (with confirmation)
reset:
    {{venv}}/bin/vimaster reset

# Run tests
test:
    {{venv}}/bin/pytest tests/ -v

# Symlink the Neovim plugin into ~/.config/nvim/lua/
link-plugin:
    mkdir -p ~/.config/nvim/lua
    ln -sf "$(pwd)/nvim/vimaster.lua" ~/.config/nvim/lua/vimaster.lua
    @echo "Plugin linked."
    @echo ""
    @echo "Add this line to your ~/.config/nvim/init.lua (or a LazyVim extra):"
    @echo '  require("vimaster")'
