# 1. 共通の指示（pierrotmask/claude-skills）。スキルはプラグイン dev-skills で届くので、ここではコピーしない
rm -rf /tmp/claude-skills-src
if git clone --depth 1 https://github.com/pierrotmask/claude-skills /tmp/claude-skills-src; then
  mkdir -p ~/.claude
  cp /tmp/claude-skills-src/setup/user-claude.md ~/.claude/CLAUDE.md || true
  # 個人のアドレスが付いたコミットを、公開リポジトリに送る前に止める
  mkdir -p /etc/claude-git-hooks
  install -m 755 /tmp/claude-skills-src/setup/pre-push /etc/claude-git-hooks/pre-push &&
    git config --system core.hooksPath /etc/claude-git-hooks || true
fi
claude plugin install frontend-design@anthropic-plugin-directory --scope user || true

# 2. 画面の点検用の字、画像・音の道具、ためし版 APK の道具
(
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y -qq --no-install-recommends fonts-noto-cjk fonts-roboto webp librsvg2-bin \
    pngquant optipng gifsicle libimage-exiftool-perl sox libsox-fmt-mp3 sqlite3 shellcheck \
    openjdk-17-jdk-headless aapt apksigner zipalign dalvik-exchange android-sdk-platform-23
  cat > /etc/fonts/local.conf <<'E'
<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig><match target="pattern">
<test name="lang" compare="contains"><string>ja</string></test>
<edit name="family" mode="append" binding="strong"><string>Noto Sans CJK JP</string></edit>
</match></fontconfig>
E
  fc-cache -f
) >/tmp/setup-apt.log 2>&1 || true &

# 3. 画像・音・字・3D（bpy＝Blender）を扱う Python の部品
pip install -q --break-system-packages scipy scikit-image soundfile fonttools \
  opencv-python-headless onnxruntime ai-edge-litert bpy==5.3.1 >/tmp/setup-pip.log 2>&1 || true &

# 4. Android の開発道具（/opt/android-sdk）
(
  A=/opt/android-sdk; U=https://dl.google.com/android/repository
  if [ ! -x $A/platform-tools/adb ]; then
    mkdir -p $A/cmdline-tools
    curl -fsSL -o /tmp/clt.zip $U/commandlinetools-linux-17093898_latest.zip
    rm -rf /tmp/clt && unzip -q /tmp/clt.zip -d /tmp/clt
    mv /tmp/clt/cmdline-tools $A/cmdline-tools/latest
    M="$A/cmdline-tools/latest/bin/sdkmanager --sdk_root=$A"
    yes | $M --licenses >/dev/null
    $M "platform-tools" "platforms;android-37.0" "build-tools;37.0.0" \
      "ndk;27.1.12297006" "cmake;3.22.1" >/dev/null
    rm -rf /tmp/clt /tmp/clt.zip
  fi
) >/tmp/setup-android.log 2>&1 || true &

# 5. 点検の道具：使いやすさ（axe）・Web の採点（lighthouse）・SVG を軽くする（svgo）
npm i -g --no-audit --no-fund axe-core@4.14.1 lighthouse@13.9.1 svgo@4.1.0 >/tmp/setup-npm.log 2>&1 || true &

# 6. 点検の道具：鍵の混入（gitleaks）・GitHub の自動作業の書きまちがい（actionlint）
(
  export GOPATH=/tmp/gop GOCACHE=/tmp/goc GOFLAGS=-modcacherw GOBIN=/usr/local/bin
  go install github.com/zricethezav/gitleaks/v8@v8.30.1
  go install github.com/rhysd/actionlint/cmd/actionlint@v1.7.12
  rm -rf /tmp/gop /tmp/goc
) >/tmp/setup-go.log 2>&1 || true &
wait
true
