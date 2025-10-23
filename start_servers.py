"""
Start script for the VPS Management System
Starts both the main backend and MCP server
"""
import subprocess
import sys
import os
import time

def start_servers():
    """Start both the main backend and MCP server"""
    try:
        # Change to project directory
        project_dir = os.path.dirname(os.path.abspath(__file__))
        os.chdir(project_dir)
        
        print("Starting VPS Management System...")
        print("=" * 50)
        
        # Start main backend server on port 8000
        print("Starting main backend server on port 8000...")
        backend_process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "127.0.0.1", 
            "--port", "8000"
        ], cwd=project_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Give backend server time to start
        time.sleep(2)
        
        # Start MCP server on port 8001
        print("Starting MCP server on port 8001...")
        mcp_process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", 
            "mcp_server.server:app", 
            "--host", "127.0.0.1", 
            "--port", "8001"
        ], cwd=project_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        print("\nServers started successfully!")
        print("Main backend: http://127.0.0.1:8000")
        print("MCP server: http://127.0.0.1:8001")
        print("\nPress Ctrl+C to stop both servers...")
        
        # Monitor processes
        try:
            while True:
                # Check if processes are still running
                if backend_process.poll() is not None:
                    print("Backend server has stopped.")
                    break
                if mcp_process.poll() is not None:
                    print("MCP server has stopped.")
                    break
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\nStopping servers...")
            backend_process.terminate()
            mcp_process.terminate()
            
            # Wait for graceful shutdown
            try:
                backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                backend_process.kill()
                
            try:
                mcp_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                mcp_process.kill()
                
            print("Servers stopped.")
            
    except Exception as e:
        print(f"Error starting servers: {e}")

if __name__ == "__main__":
    start_servers()