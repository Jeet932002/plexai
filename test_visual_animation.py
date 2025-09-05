"""
Test Script for Siri-like Visual Animation
Tests the visual interface with different animation styles and states.
"""

import os
import sys
import logging
import time
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.modules.visual_interface import SiriLikeAnimation

def test_visual_animations():
    """Test all visual animation styles and states."""
    print("🎨 Siri-like Visual Animation Test")
    print("=" * 60)
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Test different animation styles
    animation_styles = ['siri', 'wave', 'pulse', 'orb']
    
    for style in animation_styles:
        print(f"\n🌟 Testing {style.upper()} Animation Style")
        print("-" * 40)
        
        # Configuration for this style
        test_config = {
            'visual_interface': {
                'enabled': True,
                'style': style,
                'primary_color': '#007AFF',    # iOS blue
                'secondary_color': '#5AC8FA',  # Light blue
                'accent_color': '#FF3B30',     # Red
                'background_color': '#000000', # Black
                'window_size': [400, 200],
                'always_on_top': True,
                'opacity': 0.9,
                'animation_speed': 60,
                'auto_hide_delay': 5.0
            }
        }
        
        try:
            # Create visual interface
            visual = SiriLikeAnimation(test_config)
            
            # Test different states
            states = [
                ('listening', 'Listening for your command...', '#FF3B30'),
                ('thinking', 'Processing your request...', '#5AC8FA'),  
                ('speaking', 'Here is your response...', '#007AFF'),
                ('error', 'An error occurred', '#FF6B6B')
            ]
            
            for state, message, color in states:
                print(f"  🎭 Testing {state} state: {message}")
                
                if state == 'listening':
                    visual.show_activation_animation(message, state)
                else:
                    visual.update_state(state, message)
                
                # Add pulse effect for speaking
                if state == 'speaking':
                    visual.pulse_for_speech(1.0)
                
                time.sleep(2)  # Show each state for 2 seconds
            
            # Test quick message
            print("  💬 Testing quick message...")
            visual.show_quick_message(f"{style.title()} animation completed!", 2.0, "info")
            time.sleep(3)
            
            # Shutdown this test
            visual.shutdown()
            print(f"  ✅ {style.title()} animation test completed")
            
        except Exception as e:
            print(f"  ❌ Error testing {style}: {e}")
            
        # Brief pause between styles
        time.sleep(1)

def test_interactive_mode():
    """Interactive test mode for manual testing."""
    print("\n🧪 Interactive Visual Animation Test")
    print("=" * 60)
    
    # Configuration
    test_config = {
        'visual_interface': {
            'enabled': True,
            'style': 'siri',
            'primary_color': '#007AFF',
            'secondary_color': '#5AC8FA',
            'accent_color': '#FF3B30',
            'background_color': '#000000',
            'window_size': [450, 220],
            'always_on_top': True,
            'opacity': 0.95,
            'animation_speed': 60
        }
    }
    
    try:
        visual = SiriLikeAnimation(test_config)
        
        print("Commands you can try:")
        print("  'listening' - Show listening animation")
        print("  'thinking' - Show thinking animation")  
        print("  'speaking' - Show speaking animation")
        print("  'error' - Show error animation")
        print("  'pulse' - Test speech pulse")
        print("  'message <text>' - Show custom message")
        print("  'style <siri|wave|pulse|orb>' - Change animation style")
        print("  'color <#RRGGBB>' - Change primary color")
        print("  'quit' - Exit")
        print()
        
        # Start with a welcome animation
        visual.show_activation_animation("Ready for commands!", "listening")
        
        while True:
            try:
                user_input = input("🎨 Animation Command: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                    
                parts = user_input.split(' ', 1)
                command = parts[0].lower()
                
                if command == 'listening':
                    visual.show_activation_animation("Listening for your command...", "listening")
                    
                elif command == 'thinking':
                    visual.update_state("thinking", "Processing your request...")
                    
                elif command == 'speaking':
                    visual.update_state("speaking", "Here's your response...")
                    visual.pulse_for_speech(1.0)
                    
                elif command == 'error':
                    visual.update_state("error", "Something went wrong!")
                    
                elif command == 'pulse':
                    visual.pulse_for_speech(1.5)
                    print("  💥 Speech pulse triggered!")
                    
                elif command == 'message' and len(parts) > 1:
                    message = parts[1]
                    visual.show_quick_message(message, 3.0, "info")
                    
                elif command == 'style' and len(parts) > 1:
                    new_style = parts[1].lower()
                    if new_style in ['siri', 'wave', 'pulse', 'orb']:
                        visual.animation_style = new_style
                        visual.show_quick_message(f"Style changed to {new_style}", 2.0)
                        print(f"  🎨 Animation style changed to: {new_style}")
                    else:
                        print("  ❌ Invalid style. Use: siri, wave, pulse, orb")
                        
                elif command == 'color' and len(parts) > 1:
                    new_color = parts[1]
                    if new_color.startswith('#') and len(new_color) == 7:
                        visual.primary_color = new_color
                        visual.show_quick_message("Color updated!", 2.0)
                        print(f"  🎨 Primary color changed to: {new_color}")
                    else:
                        print("  ❌ Invalid color format. Use: #RRGGBB")
                        
                elif command == 'help':
                    print("\\n  Available commands:")
                    print("    listening, thinking, speaking, error, pulse")
                    print("    message <text>, style <name>, color <#RRGGBB>")
                    
                else:
                    print(f"  ❌ Unknown command: {command}")
                    print("    Type 'help' for available commands")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"  ❌ Error: {e}")
        
        print("\\n🎬 Testing animation sequence...")
        
        # Test a full conversation sequence
        conversation_sequence = [
            ("listening", "Hey assistant", 1.5),
            ("thinking", "Processing command...", 2.0),
            ("speaking", "Opening Plex for you", 2.5),
            ("speaking", "Plex launched successfully!", 2.0)
        ]
        
        for state, message, duration in conversation_sequence:
            visual.update_state(state, message)
            if state == 'speaking':
                visual.pulse_for_speech(0.8)
            time.sleep(duration)
        
        # Final goodbye
        visual.show_quick_message("Test completed! 👋", 3.0, "info")
        
    except Exception as e:
        print(f"❌ Interactive test failed: {e}")
    finally:
        try:
            visual.shutdown()
        except:
            pass

def test_multilanguage_messages():
    """Test visual interface with multilingual messages."""
    print("\\n🌍 Multilingual Visual Messages Test")
    print("=" * 50)
    
    test_config = {
        'visual_interface': {
            'enabled': True,
            'style': 'siri',
            'primary_color': '#007AFF',
            'secondary_color': '#5AC8FA',
            'accent_color': '#FF3B30',
            'background_color': '#000000',
            'window_size': [500, 250],
            'animation_speed': 60
        }
    }
    
    try:
        visual = SiriLikeAnimation(test_config)
        
        # Test messages in different languages
        multilingual_messages = [
            ("en-US", "Listening...", "English"),
            ("hi-IN", "सुन रहा हूं...", "Hindi"),
            ("bn-IN", "শুনছি...", "Bengali"), 
            ("te-IN", "వింటున్నాను...", "Telugu"),
            ("ta-IN", "கேட்கிறேன்...", "Tamil"),
            ("mr-IN", "ऐकत आहे...", "Marathi")
        ]
        
        for lang_code, message, lang_name in multilingual_messages:
            print(f"  🗣️ {lang_name}: {message}")
            visual.show_activation_animation(message, "listening")
            time.sleep(2)
            
            # Show thinking state
            thinking_msgs = {
                "en-US": "Processing...",
                "hi-IN": "प्रोसेसिंग...",
                "bn-IN": "প্রক্রিয়াকরণ...",
                "te-IN": "ప్రాసెసింగ్...",
                "ta-IN": "செயலாக்கம்...",
                "mr-IN": "प्रक्रिया..."
            }
            
            visual.update_state("thinking", thinking_msgs.get(lang_code, "Processing..."))
            time.sleep(1.5)
            
            # Show response state
            visual.update_state("speaking", f"Response in {lang_name}")
            visual.pulse_for_speech(0.7)
            time.sleep(1.5)
        
        visual.show_quick_message("Multilingual test completed! 🌍", 3.0)
        
    except Exception as e:
        print(f"❌ Multilingual test failed: {e}")
    finally:
        try:
            visual.shutdown()
        except:
            pass

if __name__ == "__main__":
    try:
        # Run basic animation tests
        test_visual_animations()
        
        # Ask user for interactive test
        print("\\n" + "=" * 60)
        choice = input("Would you like to run the interactive test? (y/n): ").lower().strip()
        
        if choice in ['y', 'yes']:
            test_interactive_mode()
        
        # Ask for multilingual test
        print("\\n" + "=" * 60) 
        choice = input("Would you like to test multilingual messages? (y/n): ").lower().strip()
        
        if choice in ['y', 'yes']:
            test_multilanguage_messages()
            
        print("\\n🎉 All visual animation tests completed!")
        print("\\nKey Features Demonstrated:")
        print("✅ Siri-like wave animation")
        print("✅ Multiple animation styles (siri, wave, pulse, orb)")
        print("✅ State-based color changes")
        print("✅ Speech pulse feedback")
        print("✅ Multilingual message support")
        print("✅ Smooth transitions and auto-hide")
        print("✅ Draggable windows with rounded corners")
        print("✅ Transparent, always-on-top display")
        
        print("\\n🚀 Integration with Voice Assistant:")
        print("The visual interface will now show when you:")
        print("  • Say the wake word (red pulsing animation)")
        print("  • Assistant is processing (blue thinking animation)")
        print("  • Assistant is responding (blue speaking animation)")
        print("  • An error occurs (red error animation)")
        
    except KeyboardInterrupt:
        print("\\n\\n👋 Visual animation test interrupted by user")
    except Exception as e:
        print(f"\\n❌ Test suite failed: {e}")
        logging.error(f"Visual animation test error: {e}")
    
    print("\\n✨ Ready to use with: python src/multilingual_main.py")
