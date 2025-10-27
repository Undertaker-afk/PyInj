"""
PyInj GUI Interface with pyimgui
Advanced DLL Injector with Anti-Detection Capabilities
"""

import sys
import os
import ctypes
import threading
import time
from typing import Optional, List, Tuple
import logging

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

try:
    import imgui
    import glfw
    import OpenGL.GL as gl
    from imgui.integrations.glfw import GlfwRenderer
except ImportError as e:
    print(f"Missing dependencies: {e}")
    print("Please install: pip install pyimgui glfw PyOpenGL")
    sys.exit(1)

from src.injector import DLLInjector, INJECTION_METHOD_LOADLIBRARY, INJECTION_METHOD_MANUAL_MAP

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PyInjGUI:
    """Main GUI class for PyInj DLL Injector"""
    
    def __init__(self):
        self.injector = DLLInjector()
        
        # Window properties
        self.window_width = 800
        self.window_height = 600
        self.window_title = "PyInj - Advanced DLL Injector"
        
        # GUI state
        self.selected_process_id = 0
        self.selected_process_name = ""
        self.dll_path = ""
        self.driver_path = ""
        self.certificate_path = ""
        self.injection_method = INJECTION_METHOD_LOADLIBRARY
        self.use_driver = False
        
        # Process list
        self.process_list = []
        self.process_list_update_time = 0
        self.refresh_process_list()
        
        # Injection status
        self.injection_status = ""
        self.injection_success = False
        self.is_injecting = False
        
        # Anti-debug options
        self.hide_from_debugger = True
        self.bypass_anti_debug = True
        
        # Initialize GLFW
        if not self.init_glfw():
            sys.exit(1)
    
    def init_glfw(self) -> bool:
        """Initialize GLFW and OpenGL"""
        try:
            if not glfw.init():
                logger.error("Failed to initialize GLFW")
                return False
            
            # Configure GLFW
            glfw.window_hint(glfw.RESIZABLE, True)
            
            # Create window
            self.window = glfw.create_window(
                self.window_width, 
                self.window_height, 
                self.window_title, 
                None, None
            )
            
            if not self.window:
                logger.error("Failed to create GLFW window")
                glfw.terminate()
                return False
            
            glfw.make_context_current(self.window)
            glfw.swap_interval(1)  # Enable vsync
            
            # Setup ImGui
            imgui.create_context()
            self.impl = GlfwRenderer(self.window)
            
            # Set callbacks
            glfw.set_window_size_callback(self.window, self.on_window_resize)
            
            return True
        except Exception as e:
            logger.error(f"GLFW initialization failed: {e}")
            return False
    
    def on_window_resize(self, window, width, height):
        """Handle window resize"""
        self.window_width = width
        self.window_height = height
    
    def refresh_process_list(self):
        """Refresh the process list"""
        try:
            self.process_list = self.injector.get_process_list()
            self.process_list_update_time = time.time()
            logger.info(f"Process list refreshed: {len(self.process_list)} processes found")
        except Exception as e:
            logger.error(f"Failed to refresh process list: {e}")
            self.process_list = []
    
    def render_process_selection(self):
        """Render process selection UI"""
        imgui.text("Target Process Selection")
        imgui.separator()
        
        # Refresh button
        if imgui.button("Refresh Process List"):
            self.refresh_process_list()
        
        imgui.same_line()
        
        # Auto-refresh checkbox
        if imgui.checkbox("Auto-refresh", time.time() - self.process_list_update_time > 30):
            self.refresh_process_list()
        
        # Process search
        search_text = imgui.input_text("Search", "", 256)
        
        # Process list
        if imgui.begin_child("ProcessList", -1, 200):
            imgui.columns(2, "ProcessColumns")
            imgui.set_column_width(0, 80)
            imgui.text("PID")
            imgui.next_column()
            imgui.text("Process Name")
            imgui.next_column()
            imgui.separator()
            
            for pid, name in self.process_list:
                # Simple search filter
                if search_text and search_text.lower() not in name.lower():
                    continue
                
                selectable = imgui.selectable(f"{pid}", self.selected_process_id == pid)
                if selectable:
                    self.selected_process_id = pid
                    self.selected_process_name = name
                
                imgui.next_column()
                imgui.text(name)
                imgui.next_column()
            
            imgui.columns(1)
            imgui.end_child()
        
        # Selected process info
        if self.selected_process_id > 0:
            imgui.text(f"Selected: {self.selected_process_name} (PID: {self.selected_process_id})")
        else:
            imgui.text("No process selected")
    
    def render_dll_configuration(self):
        """Render DLL configuration UI"""
        imgui.text("DLL Configuration")
        imgui.separator()
        
        # DLL path selection
        changed, self.dll_path = imgui.input_text("DLL Path", self.dll_path, 512)
        
        if imgui.button("Browse DLL"):
            # File dialog would go here
            # For now, just show a message
            self.injection_status = "File browser not implemented - enter path manually"
        
        # Injection method selection
        imgui.text("Injection Method:")
        if imgui.radio_button("LoadLibrary (Standard)", self.injection_method == INJECTION_METHOD_LOADLIBRARY):
            self.injection_method = INJECTION_METHOD_LOADLIBRARY
        
        if imgui.radio_button("Manual Map (Stealth)", self.injection_method == INJECTION_METHOD_MANUAL_MAP):
            self.injection_method = INJECTION_METHOD_MANUAL_MAP
        
        # Driver configuration for manual mapping
        if self.injection_method == INJECTION_METHOD_MANUAL_MAP:
            imgui.separator()
            changed, self.use_driver = imgui.checkbox("Use Windows Driver", self.use_driver)
            
            if self.use_driver:
                changed, self.driver_path = imgui.input_text("Driver Path", self.driver_path, 512)
                changed, self.certificate_path = imgui.input_text("Certificate Path", self.certificate_path, 512)
                
                if imgui.button("Browse Driver"):
                    self.injection_status = "File browser not implemented - enter path manually"
                
                imgui.same_line()
                
                if imgui.button("Browse Certificate"):
                    self.injection_status = "File browser not implemented - enter path manually"
    
    def render_anti_debug_options(self):
        """Render anti-debug options UI"""
        imgui.text("Anti-Debug Options")
        imgui.separator()
        
        changed, self.hide_from_debugger = imgui.checkbox("Hide from Debugger", self.hide_from_debugger)
        changed, self.bypass_anti_debug = imgui.checkbox("Bypass Anti-Debug", self.bypass_anti_debug)
        
        imgui.text_colored((1.0, 1.0, 0.0, 1.0), "Warning: These techniques may trigger AV/EDR")
    
    def render_injection_control(self):
        """Render injection control UI"""
        imgui.text("Injection Control")
        imgui.separator()
        
        # Validate inputs
        can_inject = (
            self.selected_process_id > 0 and
            self.dll_path and
            os.path.exists(self.dll_path) and
            not self.is_injecting
        )
        
        if self.injection_method == INJECTION_METHOD_MANUAL_MAP and self.use_driver:
            can_inject = can_inject and self.driver_path and self.certificate_path
        
        # Inject button
        if not can_inject:
            imgui.push_style_var(imgui.STYLE_ALPHA, 0.5)
        
        if imgui.button("Inject DLL", -1) and can_inject:
            self.perform_injection()
        
        if not can_inject:
            imgui.pop_style_var()
        
        # Injection status
        if self.injection_status:
            color = (0.0, 1.0, 0.0, 1.0) if self.injection_success else (1.0, 0.0, 0.0, 1.0)
            imgui.text_colored(color, self.injection_status)
        
        # Progress indicator
        if self.is_injecting:
            imgui.text("Injecting...")
            # Simple progress animation
            progress = (time.time() % 1.0)
            imgui.progress_bar(progress)
    
    def perform_injection(self):
        """Perform DLL injection in a separate thread"""
        def injection_thread():
            try:
                self.is_injecting = True
                self.injection_status = "Starting injection..."
                self.injection_success = False
                
                logger.info(f"Starting injection: PID={self.selected_process_id}, DLL={self.dll_path}")
                
                # Perform injection
                success = self.injector.inject_dll(
                    self.selected_process_id,
                    self.dll_path,
                    self.injection_method,
                    self.driver_path if self.use_driver else None,
                    self.certificate_path if self.use_driver else None
                )
                
                self.injection_success = success
                
                if success:
                    self.injection_status = f"Injection successful! DLL injected into {self.selected_process_name}"
                    logger.info("Injection completed successfully")
                else:
                    self.injection_status = "Injection failed - check logs for details"
                    logger.error("Injection failed")
                
            except Exception as e:
                self.injection_status = f"Injection error: {str(e)}"
                self.injection_success = False
                logger.error(f"Injection exception: {e}")
            finally:
                self.is_injecting = False
        
        # Start injection in separate thread to avoid blocking GUI
        thread = threading.Thread(target=injection_thread)
        thread.daemon = True
        thread.start()
    
    def render_main_window(self):
        """Render the main window"""
        imgui.set_next_window_size(self.window_width - 20, self.window_height - 20, imgui.ONCE)
        
        expanded, opened = imgui.begin("PyInj - Advanced DLL Injector", True)
        
        if expanded:
            # Process selection section
            if imgui.collapsing_header("Process Selection", True):
                self.render_process_selection()
            
            imgui.separator()
            
            # DLL configuration section
            if imgui.collapsing_header("DLL Configuration", True):
                self.render_dll_configuration()
            
            imgui.separator()
            
            # Anti-debug options section
            if imgui.collapsing_header("Anti-Debug Options", True):
                self.render_anti_debug_options()
            
            imgui.separator()
            
            # Injection control section
            if imgui.collapsing_header("Injection Control", True):
                self.render_injection_control()
            
            imgui.separator()
            
            # Status bar
            imgui.text(f"Status: {'Ready' if not self.is_injecting else 'Injecting...'}")
            imgui.same_line()
            imgui.text(f"Processes: {len(self.process_list)}")
        
        imgui.end()
    
    def run(self):
        """Main GUI loop"""
        try:
            while not glfw.window_should_close(self.window):
                glfw.poll_events()
                
                # Start new frame
                self.impl.process_inputs()
                imgui.new_frame()
                
                # Render GUI
                self.render_main_window()
                
                # Render
                gl.glClearColor(0.1, 0.1, 0.1, 1.0)
                gl.glClear(gl.GL_COLOR_BUFFER_BIT)
                imgui.render()
                self.impl.render(imgui.get_draw_data())
                
                glfw.swap_buffers(self.window)
        
        except Exception as e:
            logger.error(f"GUI error: {e}")
        finally:
            # Cleanup
            self.impl.shutdown()
            glfw.terminate()

def main():
    """Main entry point"""
    try:
        # Check if running on Windows
        if sys.platform != "win32":
            print("Error: PyInj requires Windows to run")
            sys.exit(1)
        
        # Check administrator privileges
        try:
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if not is_admin:
                print("Warning: Running without administrator privileges may limit functionality")
        except:
            print("Warning: Could not check administrator privileges")
        
        # Create and run GUI
        app = PyInjGUI()
        app.run()
        
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        logger.error(f"Application error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()