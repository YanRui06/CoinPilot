import json
import os
import sys

def load_config():
    try:
        # 获取项目根目录 (假设 utils/config.py 在根目录的 utils 文件夹下)
        root_dir = os.path.dirname(os.path.dirname(__file__))
        config_path = os.path.join(root_dir, 'config.json')
        
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("未找到 config.json 配置文件。")
        sys.exit(1)
