import os
import subprocess
import sys
import webbrowser
import time
import socket
import traceback
from pathlib import Path


def is_port_open(port, host='localhost'):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception as e:
        print(f"端口检查错误: {e}")
        return False


def main():
    try:
        project_dir = Path(__file__).resolve().parent
        app_file = project_dir / "app.py"
        
        print(f"项目目录: {project_dir}")
        print(f"app.py 路径: {app_file}")
        print(f"app.py 是否存在: {app_file.exists()}")
        
        env = os.environ.copy()
        env["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
        env["STREAMLIT_SERVER_HEADLESS"] = "true"
        
        if is_port_open(8501):
            print("警告: 8501 端口已被占用")
            webbrowser.open("http://localhost:8501")
            return
        
        cmd = [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(app_file),
            "--server.headless=true",
            "--server.port=8501",
            "--browser.gatherUsageStats=false",
            "--server.runOnSave=false",
        ]
        
        print(f"\n启动命令: {' '.join(cmd)}")
        print("启动 Streamlit 服务器...")
        
        # 使用 subprocess 启动并捕获输出
        process = subprocess.Popen(
            cmd,
            cwd=str(project_dir),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        
        # 读取启动日志
        max_wait = 60
        waited = 0
        browser_opened = False
        server_started = False
        
        while waited < max_wait:
            # 读取输出
            if process.stdout:
                line = process.stdout.readline()
                if line:
                    print(line.strip())
                    if "You can now view your Streamlit app in your browser" in line:
                        server_started = True
            
            # 检查端口
            if not browser_opened and is_port_open(8501):
                url = "http://localhost:8501"
                print(f"\n✅ 服务器已启动，打开浏览器: {url}")
                webbrowser.open(url)
                browser_opened = True
                break
            
            time.sleep(0.5)
            waited += 0.5
            
            # 检查进程是否已退出
            if process.poll() is not None:
                print(f"\n❌ 服务器进程意外退出，退出码: {process.returncode}")
                # 读取剩余输出
                if process.stdout:
                    remaining = process.stdout.read()
                    if remaining:
                        print("进程输出:")
                        print(remaining)
                break
        
        if not browser_opened:
            print(f"\n❌ 服务器启动超时 ({max_wait}秒)")
            print("请检查端口是否被占用，或手动访问 http://localhost:8501")
        
        if server_started:
            print("\n保持服务器运行中... (按 Ctrl+C 停止)")
            try:
                process.wait()
            except KeyboardInterrupt:
                print("\n正在关闭服务器...")
                process.terminate()
                process.wait()
    
    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        print("详细错误信息:")
        traceback.print_exc()
        input("按 Enter 键退出...")


if __name__ == "__main__":
    print("========================================")
    print("FlowerCNN Lab 启动器")
    print("========================================")
    main()
