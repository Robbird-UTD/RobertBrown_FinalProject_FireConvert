#Imports
import os
import moviepy.editor
from moviepy.editor import ImageSequenceClip
from moviepy.editor import VideoFileClip
import cv2
import glob
import numpy
from pathlib import Path
from PIL import Image

#Variables

#EmptyVariables
FPSVary = 24
#Directories
ScriptDir= os.path.dirname(os.path.abspath(__file__))
NewFiles = os.path.join(ScriptDir, "NewFiles")
NewFrames = os.path.join(NewFiles, "NewFrames")
EditedFrames = os.path.join(NewFiles, "EditedFrames")
OriginalFiles = os.path.join(ScriptDir, "OriginalFiles")

#Files
OGVideo = glob.glob(os.path.join(OriginalFiles, "*.mp4"))[0]


def main():
    TransAffect = input("What Style Transparency?: ")
    GreenOrTransp = "Fih"
    print(TransAffect)
    if TransAffect == "Green":
        GreenOrTransp = "Green"
    else:
        GreenOrTransp = "Fih"
    print(GreenOrTransp)
    ExportFrames(OGVideo, NewFrames)
    StyleChoice = int(input("What Style?: "))
    TransChoice = int(input("What is the transparency threshold?: ") )
    if TransChoice >= 250:
        TransChoice = 40
        print("Too High! Set to default")
    if StyleChoice == 1:
        EditFrames(NewFrames, EditedFrames, StyleChoice, Trans=TransChoice, GreenOrTrans=GreenOrTransp)
    elif StyleChoice == 3:
        Inp1 = int(input("Grey Threshold?: "))
        if Inp1 >= 255: Inp1 = 254
        elif Inp1 <= TransChoice: Inp1 = TransChoice + 1
        
        Inp2 = int(input("White Threshold?: "))
        if Inp2 <= Inp1: Inp2 = Inp1 + 1
        elif Inp2 > 255: Inp2 = 255
        
        EditFrames(NewFrames, EditedFrames, StyleChoice, Trans=TransChoice, S3LNum=Inp1, S3HNum=Inp2)
    else:
        Inp3 = int(input("White Threshold?: "))
        if Inp3 <= TransChoice: Inp3 = TransChoice + 1
        elif Inp3 > 255: Inp3 = 255

        EditFrames(NewFrames, EditedFrames, StyleChoice, Trans=TransChoice, S2Num=Inp3)

    TurnIntoVideo(EditedFrames, NewFiles, FPS=FPSVary)




    
def CheckEmpty(OutputDir):
    CheckEmpty = any(
        os.path.isfile(item)
        for item in glob.iglob(os.path.join(OutputDir, '*'))
    )
    if CheckEmpty:
        print("Has Files")
    return CheckEmpty

def ExportFrames(Video, OutputDir):
    if CheckEmpty(OutputDir): return

    Clip = VideoFileClip(Video)
    FPSVary = Clip.fps
    OutputPattern = os.path.join(OutputDir, "frame_%06d.jpg")
    Clip.write_images_sequence(OutputPattern)
    Clip.close
    
def EditFrames(InputDir, OutputDir, Style=2, Trans=40, S3LNum=150, S3HNum=230, S2Num=180, GreenOrTrans="Green"):
    
    if CheckEmpty(OutputDir): return

    folder = Path(InputDir)
    print(GreenOrTrans)


    for item in folder.iterdir():
        OGImage = cv2.imread(item)
        HSV = cv2.cvtColor(OGImage, cv2.COLOR_BGR2HSV)
        Brightness = HSV[:, :, 2]

        Height, Width = OGImage.shape[:2]

        Array = numpy.zeros((Height, Width, 4), dtype=numpy.uint8)
        if GreenOrTrans == "Green":
            Array[:, :] = [0, 255, 0, 255]
        else:
            Array[:, :] = [0, 0, 0, 0]

        
        Tranparent = Brightness <= Trans
        
        if GreenOrTrans == "Green":
            Array[Tranparent] = [0, 255, 0, 255]
        else:
            Array[Tranparent] = [0, 0, 0, 0]

        if Style == 1:
            Style1 = Brightness > Trans
            Array[Style1] = [255, 255, 255, 255]

        elif Style == 3:
            LowS3 = ( Brightness > Trans ) & ( Brightness <= S3LNum)
            MidS3 = (Brightness > S3LNum) & ( Brightness <= S3HNum)
            HighS3 = Brightness > S3HNum
            Array[LowS3] = [0, 0, 0, 255]
            Array[MidS3] = [127, 127, 127, 255]
            Array[HighS3] = [255, 255, 255, 255]

        else:
            BlackS2 = (Brightness > Trans) & (Brightness <= S2Num)
            WhiteS2 = Brightness > S2Num
            Array[BlackS2] = [0, 0, 0, 255]
            Array[WhiteS2] = [255, 255, 255, 255]

        OutputPath = os.path.join(OutputDir, f"Edited_{item.stem}.png")
        cv2.imwrite(OutputPath, Array)

def TurnIntoVideo(InputDir, OutputDir, FPS):
    
    OutputPath = os.path.join(OutputDir, "OutputVideo.mp4")
    Clip = ImageSequenceClip(InputDir, fps=FPS)
    Clip.write_videofile(OutputPath, codec="libx264")
    


if __name__ == "__main__":
 main()
