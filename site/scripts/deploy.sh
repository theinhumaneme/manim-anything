#!/usr/bin/env bash
# Build the site and deploy it to Cloudflare Pages (project "patternsmith", see wrangler.toml).
#
# Usage (from anywhere):
#   site/scripts/deploy.sh               # production deploy (branch main), asks before uploading
#   site/scripts/deploy.sh --preview     # preview deploy (branch "preview" → <hash>.patternsmith.pages.dev)
#   site/scripts/deploy.sh --dry-run     # build + checks only, no upload
#   site/scripts/deploy.sh --yes         # skip the confirmation prompt
#   BRANCH=my-feature site/scripts/deploy.sh --preview   # custom preview branch name
#
# Why a fresh build dir instead of public/: `npm run dev` rewrites public/ with localhost URLs,
# so deploying public/ could ship a dev build. The build goes to a temp dir and is checked first.
#
# Requires: hugo (0.170+), sass (Dart Sass), node/npm. Wrangler runs via npx (no global install);
# log in once with `npx wrangler login`, or set CLOUDFLARE_API_TOKEN + CLOUDFLARE_ACCOUNT_ID for CI.
set -euo pipefail

PROJECT="patternsmith"
PROD_BRANCH="main"
WRANGLER="npx --yes wrangler@4"
MAX_BYTES=$((25 * 1024 * 1024))   # Cloudflare Pages per-file limit (25 MiB)

mode="production"; dry_run=0; assume_yes=0
for arg in "$@"; do
  case "$arg" in
    --preview) mode="preview" ;;
    --dry-run) dry_run=1 ;;
    -y|--yes)  assume_yes=1 ;;
    -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

SITE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$SITE_DIR"

say()  { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33mWARN:\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31mERROR:\033[0m %s\n' "$*" >&2; exit 1; }

# --- Preflight ---------------------------------------------------------------------------
for tool in hugo sass node npm; do
  command -v "$tool" >/dev/null || die "'$tool' not found on PATH"
done
[[ -d node_modules ]] || { say "Installing npm dependencies"; npm ci; }

if [[ "$mode" == "production" ]]; then
  branch="$PROD_BRANCH"
else
  branch="${BRANCH:-preview}"
  [[ "$branch" == "$PROD_BRANCH" ]] && die "Preview branch can't be '$PROD_BRANCH' (that's production)"
fi

commit_hash="$(git rev-parse HEAD 2>/dev/null || echo unknown)"
commit_msg="$(git log -1 --format=%s 2>/dev/null || echo 'manual deploy')"
dirty=false
if [[ -n "$(git status --porcelain -- . 2>/dev/null)" ]]; then
  dirty=true
  warn "site/ has uncommitted changes; the deploy will include them (not what's in git)."
fi

# --- Build -------------------------------------------------------------------------------
OUT="$(mktemp -d "${TMPDIR:-/tmp}/patternsmith-deploy.XXXXXX")"
trap 'rm -rf "$OUT"' EXIT

say "Building with $(hugo version | awk '{print $1, $2}') into $OUT"
HUGO_ENVIRONMENT=production hugo build --gc --minify --cleanDestinationDir --destination "$OUT"

# Local test videos live in static/videos/ (gitignored); production embeds YouTube instead.
if [[ -d "$OUT/videos" ]]; then
  say "Removing local test videos from the build ($(du -sh "$OUT/videos" | cut -f1))"
  rm -rf "$OUT/videos"
fi

# --- Checks ------------------------------------------------------------------------------
say "Checking build output"
[[ -f "$OUT/index.html" ]]  || die "No index.html in build output"
[[ -f "$OUT/_headers" ]]    || die "_headers missing (CSP would not be applied)"
[[ -f "$OUT/_redirects" ]]  || warn "_redirects missing (custom 404 won't apply)"

if grep -rlE 'https?://(localhost|127\.0\.0\.1)' "$OUT" --include='*.html' --include='*.xml' --include='*.json' | head -5 | grep -q .; then
  grep -rlE 'https?://(localhost|127\.0\.0\.1)' "$OUT" --include='*.html' --include='*.xml' --include='*.json' | head -5 >&2
  die "Build contains localhost URLs"
fi

# Pages referencing local /videos/*.mp4 would be broken in production (files are stripped above).
if grep -rlE '(src|poster)="?/videos/' "$OUT" --include='*.html' | head -5 | grep -q .; then
  warn "These pages still use a local lesson-video (src=/videos/…), which won't exist in production:"
  grep -rlE '(src|poster)="?/videos/' "$OUT" --include='*.html' | sed "s|^$OUT||" | head -10 >&2
  warn "Switch them to {{< lesson-video youtube=\"<ID>\" … >}} before a production deploy."
  [[ "$mode" == "production" && $dry_run -eq 0 ]] && die "Refusing production deploy with broken video embeds"
fi

too_big="$(find "$OUT" -type f -size +"${MAX_BYTES}"c)"
[[ -z "$too_big" ]] || die "Files over Cloudflare's 25 MiB limit:"$'\n'"$too_big"

file_count="$(find "$OUT" -type f | wc -l | tr -d ' ')"
say "Build OK: $file_count files, $(du -sh "$OUT" | cut -f1)"

if [[ $dry_run -eq 1 ]]; then
  say "Dry run: skipping upload"
  exit 0
fi

# --- Deploy ------------------------------------------------------------------------------
if [[ $assume_yes -eq 0 ]]; then
  printf 'Deploy to Cloudflare Pages project "%s", branch "%s" (%s)? [y/N] ' "$PROJECT" "$branch" "$mode"
  read -r reply
  [[ "$reply" =~ ^[Yy]$ ]] || { echo "Aborted."; exit 1; }
fi

say "Deploying with wrangler"
$WRANGLER pages deploy "$OUT" \
  --project-name "$PROJECT" \
  --branch "$branch" \
  --commit-hash "$commit_hash" \
  --commit-message "$commit_msg" \
  --commit-dirty="$dirty"
