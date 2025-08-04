#Python3.7 
import PIL.Image as Image
 
img=Image.open("color_picker.png")
# img.resize((48,48)).save("icon.ico")
img.resize((48,48)).save("icon.icns")