#!/usr/bin/env sh
set -eu

BASE_URL='https://meteo.weishenai.cn'
INSTALL_DIR="${HOME}/.local/bin"
TARGET="${INSTALL_DIR}/qc-meteo"
SKILL_DIR="${HOME}/.agents/skills/qingchuan-meteo"
SKILL_TARGET="${SKILL_DIR}/SKILL.md"

cleanup() {
  rm -f "${TARGET}.tmp" "${SKILL_TARGET}.tmp"
}
trap cleanup EXIT

mkdir -p "${INSTALL_DIR}" "${SKILL_DIR}"

echo "正在下载晴川观象 CLI (qc-meteo) ..."
curl -fsSL "${BASE_URL}/api/v1/cli/qc-meteo" -o "${TARGET}.tmp"
chmod +x "${TARGET}.tmp"
mv -f "${TARGET}.tmp" "${TARGET}"

echo "正在写入 Agent Skill (${SKILL_TARGET}) ..."
curl -fsSL "${BASE_URL}/api/v1/cli/SKILL.md" -o "${SKILL_TARGET}.tmp"
mv -f "${SKILL_TARGET}.tmp" "${SKILL_TARGET}"

echo "安装完成: ${TARGET}"
echo "Skill 已写入: ${SKILL_TARGET}"
case ":${PATH}:" in
  *:"${INSTALL_DIR}":*) ;;
  *) echo "提示: 请将 ~/.local/bin 加入 PATH，例如: export PATH=\"\$HOME/.local/bin:\$PATH\"" ;;
esac
echo "下一步: qc-meteo auth login --token <你的API_KEY>"
