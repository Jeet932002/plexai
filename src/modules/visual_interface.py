"""
Visual Interface Module
Creates animated visual feedback similar to Siri when the assistant is activated.
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
import math
import random
from typing import Dict, Any, Optional, Tuple, List
import logging
import os
from datetime import datetime

class SiriLikeAnimation:
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Siri-like visual animation interface.
        
        Args:
            config: Configuration dictionary containing visual settings
        """
        self.config = config.get('visual_interface', {})
        self.logger = logging.getLogger(__name__)
        
        # Animation settings
        self.enabled = self.config.get('enabled', True)
        self.animation_style = self.config.get('style', 'siri')  # siri, wave, pulse, orb
        self.primary_color = self.config.get('primary_color', '#007AFF')  # iOS blue
        self.secondary_color = self.config.get('secondary_color', '#5AC8FA')  # Light blue
        self.accent_color = self.config.get('accent_color', '#FF3B30')  # Red for listening
        self.background_color = self.config.get('background_color', '#000000')  # Black
        
        # Window settings
        self.window_size = self.config.get('window_size', (400, 200))
        self.always_on_top = self.config.get('always_on_top', True)
        self.opacity = self.config.get('opacity', 0.9)
        self.auto_hide_delay = self.config.get('auto_hide_delay', 3.0)  # seconds
        
        # Animation parameters
        self.animation_speed = self.config.get('animation_speed', 60)  # FPS
        self.wave_count = self.config.get('wave_count', 5)
        self.pulse_intensity = self.config.get('pulse_intensity', 0.3)
        
        # State variables
        self.window: Optional[tk.Toplevel] = None
        self.canvas: Optional[tk.Canvas] = None
        self.is_visible = False
        self.is_animating = False
        self.current_state = 'idle'  # idle, listening, thinking, speaking, error
        self.animation_time = 0.0
        self.hide_timer: Optional[threading.Timer] = None
        
        # Animation elements
        self.wave_elements: List[int] = []
        self.orb_elements: List[int] = []
        
        self.logger.info("Visual interface initialized")
    
    def show_activation_animation(self, message: str = "Listening...", state: str = "listening") -> None:
        """
        Show the activation animation with a message.
        
        Args:
            message: Text message to display
            state: Animation state (listening, thinking, speaking, error)
        """
        if not self.enabled:
            return
        
        try:
            self.current_state = state
            
            if not self.is_visible:
                self._create_window()
            
            self._update_message(message)
            self._start_animation()
            
            # Cancel any existing hide timer
            if self.hide_timer:
                self.hide_timer.cancel()
            
            self.logger.debug(f"Showing activation animation: {message} ({state})")
            
        except Exception as e:
            self.logger.error(f"Error showing activation animation: {e}")
    
    def hide_animation(self, delay: float = 0.0) -> None:
        """
        Hide the animation window.
        
        Args:
            delay: Delay before hiding (seconds)
        """
        if not self.enabled or not self.is_visible:
            return
        
        if delay > 0:
            if self.hide_timer:
                self.hide_timer.cancel()
            self.hide_timer = threading.Timer(delay, self._hide_window)
            self.hide_timer.start()
        else:
            self._hide_window()
    
    def update_state(self, state: str, message: str = None) -> None:
        """
        Update the animation state and message.
        
        Args:
            state: New animation state
            message: Optional message to display
        """
        if not self.enabled or not self.is_visible:
            return
        
        self.current_state = state
        
        if message:
            self._update_message(message)
        
        # Update colors based on state
        if state == 'listening':
            self._update_colors(self.accent_color, self.primary_color)
        elif state == 'thinking':
            self._update_colors(self.secondary_color, self.primary_color)
        elif state == 'speaking':
            self._update_colors(self.primary_color, self.secondary_color)
        elif state == 'error':
            self._update_colors('#FF3B30', '#FF6B6B')
        else:
            self._update_colors(self.primary_color, self.secondary_color)
    
    def pulse_for_speech(self, intensity: float = 1.0) -> None:
        """
        Create a pulse animation for speech feedback.
        
        Args:
            intensity: Pulse intensity (0.0 to 1.0)
        """
        if not self.enabled or not self.is_visible:
            return
        
        try:
            # Trigger a stronger pulse animation
            self.pulse_intensity = min(1.0, intensity * 0.5 + 0.3)
            
        except Exception as e:
            self.logger.error(f"Error creating speech pulse: {e}")
    
    def _create_window(self) -> None:
        """Create the animation window."""
        try:
            # Create the main window (hidden)
            if not hasattr(self, 'root') or not self.root.winfo_exists():
                self.root = tk.Tk()
                self.root.withdraw()  # Hide main window
                self.root.title("PlexAI")
            
            # Create the animation window
            self.window = tk.Toplevel(self.root)
            self.window.title("PlexAI")
            
            # Window properties
            width, height = self.window_size
            screen_width = self.window.winfo_screenwidth()
            screen_height = self.window.winfo_screenheight()
            
            # Center the window
            x = (screen_width - width) // 2
            y = (screen_height - height) // 2
            
            self.window.geometry(f"{width}x{height}+{x}+{y}")
            self.window.configure(bg=self.background_color)
            
            # Window settings
            self.window.overrideredirect(True)  # Remove title bar
            if self.always_on_top:
                self.window.attributes('-topmost', True)
            self.window.attributes('-alpha', self.opacity)
            
            # Create rounded corners effect
            self._make_window_rounded()
            
            # Create canvas for animation
            self.canvas = tk.Canvas(
                self.window,
                width=width,
                height=height,
                bg=self.background_color,
                highlightthickness=0,
                bd=0
            )
            self.canvas.pack(fill=tk.BOTH, expand=True)
            
            # Create message label
            self.message_label = tk.Label(
                self.window,
                text="PlexAI",
                font=("Segoe UI", 12, "normal"),
                fg="white",
                bg=self.background_color
            )
            self.message_label.place(relx=0.5, rely=0.8, anchor='center')
            
            # Bind close event
            self.window.protocol("WM_DELETE_WINDOW", self._hide_window)
            
            # Make window draggable
            self._make_draggable()
            
            self.is_visible = True
            
        except Exception as e:
            self.logger.error(f"Error creating animation window: {e}")
    
    def _make_window_rounded(self) -> None:
        """Apply rounded corners to the window (Windows 11 style)."""
        try:
            # For Windows 11, we can use window attributes
            if os.name == 'nt':
                try:
                    import ctypes
                    from ctypes import wintypes
                    
                    # Get window handle
                    hwnd = self.window.winfo_id()
                    
                    # Apply rounded corners (Windows 11)
                    DWMWA_WINDOW_CORNER_PREFERENCE = 33
                    DWMWCP_ROUND = 2
                    
                    ctypes.windll.dwmapi.DwmSetWindowAttribute(
                        hwnd,
                        DWMWA_WINDOW_CORNER_PREFERENCE,
                        ctypes.byref(ctypes.c_int(DWMWCP_ROUND)),
                        ctypes.sizeof(ctypes.c_int)
                    )
                except Exception:
                    pass  # Fallback gracefully if not supported
                    
        except Exception as e:
            self.logger.debug(f"Could not apply rounded corners: {e}")
    
    def _make_draggable(self) -> None:
        """Make the window draggable."""
        def start_drag(event):
            self.window.drag_start_x = event.x
            self.window.drag_start_y = event.y
        
        def drag_window(event):
            x = self.window.winfo_x() + event.x - self.window.drag_start_x
            y = self.window.winfo_y() + event.y - self.window.drag_start_y
            self.window.geometry(f"+{x}+{y}")
        
        self.canvas.bind("<Button-1>", start_drag)
        self.canvas.bind("<B1-Motion>", drag_window)
    
    def _start_animation(self) -> None:
        """Start the animation loop."""
        if self.is_animating:
            return
        
        self.is_animating = True
        self.animation_time = 0.0
        
        self.window.after(0, self._run_animation_frame)
    
    def _run_animation_frame(self) -> None:
        """Update the animation frame."""
        if not self.canvas or not self.window.winfo_exists():
            return
        
        try:
            # Clear canvas
            self.canvas.delete("animation")
            
            # Draw based on animation style and state
            if self.animation_style == 'siri':
                self._draw_siri_animation()
            elif self.animation_style == 'wave':
                self._draw_wave_animation()
            elif self.animation_style == 'pulse':
                self._draw_pulse_animation()
            elif self.animation_style == 'orb':
                self._draw_orb_animation()
            else:
                self._draw_siri_animation()  # Default
            
            # Schedule next frame
            if self.is_animating and self.is_visible and self.window and self.window.winfo_exists():
                self.animation_time += (1.0 / self.animation_speed)
                self.window.after(int(1000 / self.animation_speed), self._run_animation_frame)
                
        except Exception as e:
            self.logger.error(f"Animation update error: {e}")
    
    def _draw_siri_animation(self) -> None:
        """Draw Siri-style wave animation."""
        try:
            width = self.canvas.winfo_width()
            height = self.canvas.winfo_height()
            center_x = width // 2
            center_y = height // 2
            
            # Base parameters
            base_amplitude = 20
            frequency = 2.0
            wave_speed = 2.0
            
            # State-specific modifications
            if self.current_state == 'listening':
                amplitude_multiplier = 1.5 + 0.3 * math.sin(self.animation_time * 3)
                color = self.accent_color
                wave_count = 7
            elif self.current_state == 'thinking':
                amplitude_multiplier = 1.0 + 0.2 * math.sin(self.animation_time * 2)
                color = self.secondary_color
                wave_count = 5
            elif self.current_state == 'speaking':
                amplitude_multiplier = 1.8 + 0.5 * abs(math.sin(self.animation_time * 4))
                color = self.primary_color
                wave_count = 9
            else:
                amplitude_multiplier = 1.0
                color = self.primary_color
                wave_count = 5
            
            # Draw multiple wave lines
            for i in range(wave_count):
                wave_offset = (i - wave_count // 2) * 8
                wave_y = center_y + wave_offset
                
                # Create wave points
                points = []
                for x in range(0, width, 3):
                    # Calculate wave
                    progress = x / width
                    wave_amplitude = base_amplitude * amplitude_multiplier
                    wave_amplitude *= math.exp(-(progress - 0.5) ** 2 * 8)  # Fade at edges
                    
                    y_offset = wave_amplitude * math.sin(
                        progress * frequency * math.pi * 2 + 
                        self.animation_time * wave_speed + 
                        i * 0.3
                    )
                    
                    points.extend([x, wave_y + y_offset])
                
                if len(points) >= 4:
                    # Calculate alpha based on distance from center
                    alpha = max(0.3, 1.0 - abs(i - wave_count // 2) * 0.2)
                    line_color = self._blend_color_alpha(color, alpha)
                    
                    self.canvas.create_line(
                        points,
                        fill=line_color,
                        width=3 - abs(i - wave_count // 2) * 0.3,
                        smooth=True,
                        tags="animation"
                    )
            
            # Central orb
            orb_radius = 6 + 4 * amplitude_multiplier * abs(math.sin(self.animation_time * 3))
            self.canvas.create_oval(
                center_x - orb_radius,
                center_y - orb_radius,
                center_x + orb_radius,
                center_y + orb_radius,
                fill=color,
                outline="",
                tags="animation"
            )
            
        except Exception as e:
            self.logger.error(f"Error drawing Siri animation: {e}")
    
    def _draw_wave_animation(self) -> None:
        """Draw wave-style animation."""
        try:
            width = self.canvas.winfo_width()
            height = self.canvas.winfo_height()
            center_y = height // 2
            
            # Multiple waves with different frequencies
            for wave_idx in range(3):
                points = []
                frequency = 0.02 + wave_idx * 0.01
                amplitude = 30 - wave_idx * 8
                phase = self.animation_time * 2 + wave_idx * math.pi / 3
                
                for x in range(width):
                    y = center_y + amplitude * math.sin(x * frequency + phase)
                    points.extend([x, y])
                
                alpha = 0.7 - wave_idx * 0.2
                color = self._blend_color_alpha(self.primary_color, alpha)
                
                self.canvas.create_line(
                    points,
                    fill=color,
                    width=4 - wave_idx,
                    smooth=True,
                    tags="animation"
                )
                
        except Exception as e:
            self.logger.error(f"Error drawing wave animation: {e}")
    
    def _draw_pulse_animation(self) -> None:
        """Draw pulse-style animation."""
        try:
            width = self.canvas.winfo_width()
            height = self.canvas.winfo_height()
            center_x = width // 2
            center_y = height // 2
            
            # Create pulsing circles
            base_radius = 20
            pulse_phase = self.animation_time * 3
            
            for i in range(4):
                radius = base_radius + i * 15 + 10 * math.sin(pulse_phase - i * 0.5)
                alpha = max(0.1, 0.8 - i * 0.2 - 0.3 * abs(math.sin(pulse_phase - i * 0.5)))
                
                color = self._blend_color_alpha(
                    self.primary_color if i % 2 == 0 else self.secondary_color,
                    alpha
                )
                
                self.canvas.create_oval(
                    center_x - radius,
                    center_y - radius,
                    center_x + radius,
                    center_y + radius,
                    outline=color,
                    width=2,
                    fill="",
                    tags="animation"
                )
                
        except Exception as e:
            self.logger.error(f"Error drawing pulse animation: {e}")
    
    def _draw_orb_animation(self) -> None:
        """Draw orb-style animation."""
        try:
            width = self.canvas.winfo_width()
            height = self.canvas.winfo_height()
            center_x = width // 2
            center_y = height // 2
            
            # Main orb
            base_radius = 40
            pulse = 1.0 + 0.3 * math.sin(self.animation_time * 4)
            radius = base_radius * pulse
            
            # Gradient effect with multiple circles
            for i in range(10):
                current_radius = radius * (1.0 - i * 0.1)
                alpha = 0.8 - i * 0.08
                
                color = self._blend_color_alpha(self.primary_color, alpha)
                
                self.canvas.create_oval(
                    center_x - current_radius,
                    center_y - current_radius,
                    center_x + current_radius,
                    center_y + current_radius,
                    fill=color,
                    outline="",
                    tags="animation"
                )
            
            # Floating particles
            particle_count = 8
            for i in range(particle_count):
                angle = (i / particle_count) * 2 * math.pi + self.animation_time
                distance = 80 + 20 * math.sin(self.animation_time * 2 + i)
                
                x = center_x + distance * math.cos(angle)
                y = center_y + distance * math.sin(angle)
                
                particle_radius = 3 + 2 * abs(math.sin(self.animation_time * 3 + i))
                
                self.canvas.create_oval(
                    x - particle_radius,
                    y - particle_radius,
                    x + particle_radius,
                    y + particle_radius,
                    fill=self.secondary_color,
                    outline="",
                    tags="animation"
                )
                
        except Exception as e:
            self.logger.error(f"Error drawing orb animation: {e}")
    
    def _blend_color_alpha(self, color: str, alpha: float) -> str:
        """Blend a color with alpha transparency."""
        try:
            # Simple alpha blending with black background
            if color.startswith('#'):
                r = int(color[1:3], 16)
                g = int(color[3:5], 16)
                b = int(color[5:7], 16)
                
                # Blend with background
                r = int(r * alpha)
                g = int(g * alpha)
                b = int(b * alpha)
                
                return f"#{r:02x}{g:02x}{b:02x}"
            
            return color
            
        except Exception:
            return color
    
    def _update_message(self, message: str) -> None:
        """Update the displayed message."""
        if self.message_label and self.window and self.window.winfo_exists():
            try:
                self.message_label.config(text=message)
            except Exception as e:
                self.logger.error(f"Error updating message: {e}")
    
    def _update_colors(self, primary: str, secondary: str) -> None:
        """Update animation colors."""
        self.primary_color = primary
        self.secondary_color = secondary
    
    def _hide_window(self) -> None:
        """Hide the animation window."""
        try:
            if self.hide_timer:
                self.hide_timer.cancel()
                self.hide_timer = None
            
            self.is_animating = False
            
            if self.window and self.window.winfo_exists():
                self.window.destroy()
                self.window = None
                self.canvas = None
                self.message_label = None
            
            self.is_visible = False
            
        except Exception as e:
            self.logger.error(f"Error hiding window: {e}")
    
    def show_quick_message(self, message: str, duration: float = 2.0, state: str = "info") -> None:
        """
        Show a quick message with animation.
        
        Args:
            message: Message to display
            duration: How long to show the message
            state: Visual state for the message
        """
        if not self.enabled:
            return
        
        try:
            self.show_activation_animation(message, state)
            self.hide_animation(duration)
            
        except Exception as e:
            self.logger.error(f"Error showing quick message: {e}")
    
    def shutdown(self) -> None:
        """Shutdown the visual interface."""
        try:
            self.enabled = False
            self.is_animating = False
            
            if self.hide_timer:
                self.hide_timer.cancel()
            
            self._hide_window()
            
            if hasattr(self, 'root') and self.root:
                self.root.quit()
                self.root.destroy()
            
            self.logger.info("Visual interface shutdown complete")
            
        except Exception as e:
            self.logger.error(f"Error during visual interface shutdown: {e}")


# Test the visual interface
if __name__ == "__main__":
    import logging
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Test configuration
    test_config = {
        'visual_interface': {
            'enabled': True,
            'style': 'siri',
            'primary_color': '#007AFF',
            'secondary_color': '#5AC8FA',
            'accent_color': '#FF3B30',
            'animation_speed': 60,
            'auto_hide_delay': 5.0
        }
    }
    
    print("🎨 Visual Interface Test")
    print("=" * 40)
    
    # Create visual interface
    visual = SiriLikeAnimation(test_config)
    
    try:
        # Test different states
        print("Testing activation animation...")
        visual.show_activation_animation("Listening...", "listening")
        time.sleep(3)
        
        print("Testing thinking state...")
        visual.update_state("thinking", "Processing...")
        time.sleep(2)
        
        print("Testing speaking state...")
        visual.update_state("speaking", "Responding...")
        visual.pulse_for_speech(0.8)
        time.sleep(2)
        
        print("Testing error state...")
        visual.update_state("error", "Error occurred")
        time.sleep(2)
        
        print("Testing quick message...")
        visual.show_quick_message("Task completed!", 2.0, "info")
        time.sleep(3)
        
        print("✅ Visual interface test completed!")
        
        # Keep alive for manual testing
        print("\n🧪 Manual Test Mode")
        print("The animation window should be visible.")
        print("Try different commands:")
        print("  - Type 'listening' to show listening animation")
        print("  - Type 'thinking' to show thinking animation")
        print("  - Type 'speaking' to show speaking animation")
        print("  - Type 'error' to show error animation")
        print("  - Type 'quit' to exit")
        print()
        
        while True:
            try:
                user_input = input("Command: ").strip().lower()
                if user_input == 'quit':
                    break
                elif user_input == 'listening':
                    visual.show_activation_animation("Listening for your command...", "listening")
                elif user_input == 'thinking':
                    visual.update_state("thinking", "Processing your request...")
                elif user_input == 'speaking':
                    visual.update_state("speaking", "Here's your response...")
                    visual.pulse_for_speech(1.0)
                elif user_input == 'error':
                    visual.update_state("error", "Something went wrong")
                elif user_input.startswith('message '):
                    message = user_input[8:]
                    visual.show_quick_message(message, 3.0)
                else:
                    print("Unknown command. Try: listening, thinking, speaking, error, or 'message <text>'")
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
    finally:
        visual.shutdown()
        print("\n👋 Visual interface test completed!")
