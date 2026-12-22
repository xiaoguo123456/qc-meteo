#!/usr/bin/env sh
set -eu

INSTALL_DIR="${HOME}/.local/bin"
TARGET="${INSTALL_DIR}/qc-meteo"
mkdir -p "${INSTALL_DIR}"

echo "正在下载晴川观象 CLI (qc-meteo) ..."
curl -fsSL "https://meteo.weishenai.cn/api/v1/cli/qc-meteo" -o "${TARGET}"
chmod +x "${TARGET}"

echo "安装完成: ${TARGET}"
case ":${PATH}:" in
  *:"${INSTALL_DIR}":*) ;;
  *) echo "提示: 请将 ~/.local/bin 加入 PATH，例如: export PATH=\"\$HOME/.local/bin:\$PATH\"" ;;
esac
echo "下一步: qc-meteo auth login --token <你的API_KEY>"
