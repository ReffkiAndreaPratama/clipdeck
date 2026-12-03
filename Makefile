.PHONY: install scan serve
install: ; bash scripts/install.sh
scan: ; . .venv/bin/activate && python -m clipdeck.app library --scan
serve: ; . .venv/bin/activate && python -m clipdeck.app library --serve
