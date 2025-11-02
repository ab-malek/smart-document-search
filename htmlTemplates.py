import base64
import os

def get_base64_image(image_path):
    """Convert image to base64 string"""
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except FileNotFoundError:
        return None

# Get current directory
current_dir = os.path.dirname(os.path.abspath(__file__))

# Convert images to base64
bot_image_path = os.path.join(current_dir, "static", "bot_dp.png")
user_image_path = os.path.join(current_dir, "static", "user_dp.png")

bot_image_base64 = get_base64_image(bot_image_path)
user_image_base64 = get_base64_image(user_image_path)

css = '''
<style>
.chat-message {
    padding: 1.5rem; border-radius: 0.5rem; margin-bottom: 1rem; display: flex
}
.chat-message.user {
    background-color: #2b313e
}
.chat-message.bot {
    background-color: #475063
}
.chat-message .avatar {
  width: 20%;
}
.chat-message .avatar img {
  max-width: 78px;
  max-height: 78px;
  border-radius: 50%;
  object-fit: cover;
}
.chat-message .message {
  width: 80%;
  padding: 0 1.5rem;
  color: #fff;
}
'''

# Use base64 encoded images or fallback icons
bot_img_src = f"data:image/png;base64,{bot_image_base64}" if bot_image_base64 else "https://via.placeholder.com/78x78/475063/ffffff?text=🤖"
user_img_src = f"data:image/png;base64,{user_image_base64}" if user_image_base64 else "https://via.placeholder.com/78x78/2b313e/ffffff?text=👤"

bot_template = f'''
<div class="chat-message bot">
    <div class="avatar">
        <img src="{bot_img_src}" style="max-height: 78px; max-width: 78px; border-radius: 50%; object-fit: cover;">
    </div>
    <div class="message">{{{{MSG}}}}</div>
</div>
'''

user_template = f'''
<div class="chat-message user">
    <div class="avatar">
        <img src="{user_img_src}" style="max-height: 78px; max-width: 78px; border-radius: 50%; object-fit: cover;">
    </div>    
    <div class="message">{{{{MSG}}}}</div>
</div>
'''
