#improting neccessary packages
import cv2 
import numpy as np

Width = 640
Height = 480
# Create a black image
img = np.zeros((Height,Width,3), np.uint8)
#========================================

#Thoughts:
#Yellow = Orange + Red
#Height = 480
#Width = 640
#customize number of lanes -> n_lanes. Then lane_size = Width/n_lanes 
#Ask the user for lane number
#Function to draw dotted line for the lanes to resemple the streets
#get the index where the car is using its position
#Centralize the car
#Draw a red triangle for the car
#end of thoughts
#====================================
Width = 640
Height = 480
Y = Height - 80 #The task want the car near the bottom
SIZE = 30 
#The dot function
def draw_dotted_line(img, pt1, pt2, color, thickness=1, gap=10):
    """
    Draws a dotted/dashed line on an image between pt1 and pt2.
    
    gap: Total pixels allocated for one full cycle (dash length + blank gap)
    """
    # Calculate total distance between points
    dist = np.linalg.norm(np.array(pt1) - np.array(pt2))
    
    # Determine the number of segments to draw
    pts_num = int(dist / gap)
    
    # Generate points along the line segment
    x_vals = np.linspace(pt1[0], pt2[0], pts_num)
    y_vals = np.linspace(pt1[1], pt2[1], pts_num)
    
    # Iterate and draw tiny line segments
    for i in range(pts_num - 1):
        # Draw on alternating iterations to create the "dots"
        if i % 2 == 0:
            start = (int(x_vals[i]), int(y_vals[i]))
            end = (int(x_vals[i + 1]), int(y_vals[i + 1]))
            cv2.line(img, start, end, color, thickness)

#--------------------------------------------
#track color and then calling the dot function
def draw_track(img, n_lane):

    lane_size = Width / n_lane
    #track color
    img[:, :] = (50, 50, 50)

    for i in range(1, n_lane):
        x_pos = i*lane_size
        draw_dotted_line(img, (x_pos,0), (x_pos,Height), (0,255,255))

#---------------------------------------
def get_lane(x_position, n_lanes):
    
    #Convert x position to lane index
    
    if x_position < 0:
        x_position = 0
    if x_position >= Width:
        x_position = Width- 1
    
    lane_width = Width / n_lanes
    lane_index = int(x_position / lane_width)
    
    if lane_index >= n_lanes:
        lane_index = n_lanes - 1
    
    return lane_index

#------------------------------------
#Centering te car
def get_center(lane_index, n_lanes):
    #getting the size as always
    lane_size = Width / n_lanes
    #we have the index starting from 0 so if it is in te second lane then we should move size and a half 
    return lane_index*lane_size + (lane_size/2)

#------------------------------------
#Triangle car
def triangle(img, p1, p2, p3):
   
# Draw the triangle
    cv2.line(img, p1, p2, (0, 0, 255), 3)  # Red line
    cv2.line(img, p2, p3, (0, 0, 255), 3)
    cv2.line(img, p1, p3, (0, 0, 255), 3)

#------------------------------------------
def update(img, X, n_lanes, lane):
    # Get the lane based
    new_lane = get_lane(X, n_lanes)
    
    # Get the center of that lane
    car_x = get_center(new_lane, n_lanes)

    #coordinates
    p1 = (int(car_x-(SIZE/2)), int(Y)) #bottom left
    p2 = (int(car_x+(SIZE/2)), int(Y))  #bottom right
    p3 = (int(car_x), int(Y-SIZE))   #top

    # Draw at new position
    triangle(img, p1, p2, p3)
    
    # Return updated information
    return new_lane, car_x

#----------------------------------

n_lane = int(input(f"Enter the lane number: "))
draw_track(img, n_lane) 
index = int(get_lane(200, n_lane))
X = int(get_center(index, n_lane))
p1 = (X-int((SIZE/2)),int(Y)) #bottom left
p2 = (X+int((SIZE/2)),int(Y)) #bottom right
p3 = (X, int(Y+SIZE)) #Top
triangle(img,p1, p2, p3)

#----------------------------------------------
cv2.imshow("window", img)
cv2.waitKey(0)
cv2.destroyAllWindows()