# Custom Hunting Feature Implementation

## Tasks
- [ ] Add --custom flag to parser.py
- [ ] Add --raw-hunter-names flag to parser.py (only works with --list)
- [ ] Update Config dataclass to include custom_hunters
- [ ] Update __main__.py to pass custom_hunters to config
- [ ] Modify handler.py subscribe methods to check if hunter is allowed
- [ ] Update list_hunters() to support --raw-hunter-names
- [ ] Ensure Discovery hunters (core) always run
- [ ] Write unit tests for custom hunter filtering
- [ ] Run existing tests to ensure backward compatibility
