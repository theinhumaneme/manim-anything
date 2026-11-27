{
  description = "manim-anything: script -> narrated Manim video (Qwen3-TTS voice, Qwen3-ASR checks) dev environment";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs { inherit system; };
        lib = pkgs.lib;
        python = pkgs.python312;

        # LaTeX for Manim's Tex/MathTex (latex + dvisvgm) with the packages Manim's default templates use.
        tex = pkgs.texliveMedium.withPackages (ps: with ps; [
          standalone preview doublestroke relsize everysel setspace rsfs calligra
          wasysym ragged2e physics mathastext dvisvgm babel-english
        ]);

        # Fonts: Open Sans and JetBrains Mono ship in ./fonts; the serif face is Charter on macOS (system font),
        # Charis SIL (its open-licence near-twin) everywhere else.
        fontsConf = pkgs.makeFontsConf { fontDirectories = [ pkgs.charis-sil ./fonts ]; };

        # Native libraries that PyPI wheels (torch, soundfile, manimpango, pycairo) expect at run time on Linux.
        runtimeLibs = with pkgs; [ stdenv.cc.cc.lib zlib libsndfile cairo pango glib ];
      in {
        devShells.default = pkgs.mkShell {
          packages = with pkgs; [
            python uv
            ffmpeg tex
            cairo pango pkg-config        # build deps if a manimpango/pycairo wheel is unavailable
            nodejs_22                     # `npx skills experimental_install` (agent skills from skills-lock.json)
            sox                           # optional; silences a qwen-tts warning
            git
          ];

          # Use Nix's Python for every venv; never let uv download its own.
          UV_PYTHON = "${python}/bin/python3.12";
          UV_PYTHON_DOWNLOADS = "never";

          shellHook = ''
            ${lib.optionalString pkgs.stdenv.isLinux ''
              export LD_LIBRARY_PATH="${lib.makeLibraryPath runtimeLibs}''${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
              export FONTCONFIG_FILE="${fontsConf}"
              export MA_FONT_SERIF="''${MA_FONT_SERIF:-Charis SIL}"
            ''}
            echo "manim-anything dev shell: python $(python3 --version | cut -d' ' -f2), uv $(uv --version | cut -d' ' -f2), ffmpeg, LaTeX, node"
            if [ ! -x .venv/bin/python ] || [ ! -x .venv-tts/bin/python ] || [ ! -x .venv-asr/bin/python ]; then
              echo "  first time here? run: tools/setup.sh   (add --skills to install the agent skills)"
            fi
          '';
        };
      });
}
