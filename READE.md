
安装依赖（建议虚拟环境）：
python3.12 -m venv project-venv12
source project-venv12/bin/activate
# 现在python命令指向3.12（仅在虚拟环境中）
python --version  # 显示3.12.10



# 先激活虚拟环境，然后安装依赖：
source .venv312/bin/activate
# 安装依赖
python -m pip install langchain langchain-openai
# 退出虚拟环境
deactivate