.PHONY: build check test verify serve docker clean
build:   ; node scripts/build.mjs
check:   ; node scripts/check.mjs
test:    ; python3 tests/run_all.py
verify: build check test
serve: build ; node scripts/serve.mjs 8080
docker:  ; docker compose up --build
clean:   ; rm -rf dist
