import pygame
from pygame.locals import *
import random
import sys
import time
import sqlite3

#initalising pygame and fonts
pygame.init
pygame.font.init()

#This allows me to have the apply movement in both the x and y directions
vec = pygame.math.Vector2
#These will be the acceleration and friction of the character
#used to make the movement more realistic
acc = 0.5
fric = -0.10

#Creates a window that is 1275x700 and called Cosmic Odyssey
screen = pygame.display.set_mode((1270,700))
pygame.display.set_caption("Cosmic Odyssey")
#Loading the images for the background and scaling it to fit the window
bg = pygame.image.load("Space background.jpg")
bg = pygame.transform.scale(bg, (1270,700))
bg2 = pygame.transform.scale(bg, (1270,700))

#Allows for a scrolling background by getting the x value and width of background
bgX = 0
bgX2 = bg2.get_width()

#Creating a Heads up display for user
HUD = pygame.image.load("Transparent.jpeg").convert_alpha()
HUD = pygame.transform.scale(HUD, (1270,700))
HUD.fill((0,0,0,0))

#This is how the text will look like on buttons
font = pygame.font.SysFont("gadugi", 60)
font2 = pygame.font.SysFont("gadugi", 30)
font3 = pygame.font.SysFont("gadugi", 25)
font4 = pygame.font.SysFont("gadugi", 27)
font5 = pygame.font.SysFont("gadugi", 50)

#Allows the game to switch between screens
menu = 0
HTP = 1
game = 2
gameOver = 3
pause = 4
leaderboard = 5
quiz = 6
state = menu

#Controls how smoothly the game appears
FPS = 60
FramePerSec = pygame.time.Clock()

#A class which will allow me to make different buttons
class Button(pygame.sprite.Sprite):
    #Creates an instance of the class with parameters passed
    def __init__(self, width, height,x, y, text, colour,font):
        super().__init__()
        self.width = width
        self.height = height
        self.x = x
        self.y = y
        self.font = font
        self.text = self.font.render(text, True, (255, 255, 0))
        self.colour = colour
        self.center = (self.x+self.width/2, self.y+self.height/2)
        self.surf = pygame.Surface((self.width, self.height))
        self.rect = self.surf.get_rect(center=(self.center))

    #Drawing the button screen with text in the centre of each button
    def drawButton(self,bg):
        pygame.draw.rect(bg,self.colour,pygame.Rect(self.x,self.y,self.width,self.height))
        textCentre = self.text.get_rect(center=(self.center))
        bg.blit(self.text, textCentre)    

#A class which will allow me to randomly generate platforms 
#of varying size and randomly give them a position
class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, colour):
        super().__init__()
        self.width = width
        self.surf = pygame.Surface((self.width,height))
        self.surf.fill(colour)
        self.x = x
        self.y = y
        self.rect = self.surf.get_rect(center=(self.x,self.y))

#A class which will allow me to make create the player 
#character and allow it to be controlled by the user
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        #The player is given attributes of pos(position), vel(velocity)
        #and acc(acceleration) which are given vector values
        self.pos = vec((635, 360))        
        self.vel = vec(0,0)
        self.acc = vec(0,0) 
        
        #an image is loaded and transformed to a suitable size
        self.playerSprite = pygame.image.load("Astronaut.png").convert_alpha()
        self.playerSprite = pygame.transform.scale(self.playerSprite, (57,77))
        self.flipped = 1

        #A surface is created and is made transparent. The rect of the image 
        #is retrieved and the image is blitted to the surface.
        self.surf = pygame.Surface((57,77), pygame.SRCALPHA,32)
        self.rect = self.playerSprite.get_rect()
        
        #This is the number of lives the player will have at the start of the game
        self.lives = 3

    def move(self):
        #This set the downward acceleration to a vector of [0,0.5]
        #which will acts a gravity on the player
        self.acc = vec(0,0.5)
        
        #Checks which key has been pressed and will move the player 
        #in that direction with an acceleration of 0.5 but in the x direction
        #It will also set a flap which will state if it needs to be flipped or not.
        pressed_keys = pygame.key.get_pressed()
        if pressed_keys[K_LEFT] or pressed_keys[K_a]:
            self.acc.x = -acc
            self.flipped = -1
        if pressed_keys[K_RIGHT] or pressed_keys[K_d]:
            self.acc.x = acc
            self.flipped = 1

        #This line makes sure that the player does not keep accelrating
        self.acc.x += self.vel.x * fric
        #Increase the players velocity through acceleration
        self.vel += self.acc
        #Updates the postion of the player
        self.pos += self.vel + 0.5 * self.acc        
       
        #Makes sure the player can't exit out of the left side of the screen
        if self.pos.x < 0:
            self.pos.x = 0
  
        #Moves the character rect to the position it should be in
        self.rect.midbottom = self.pos

    #This method flips the player sprite to the direction it is moving
    def flip(self):
        if self.flipped == -1:
            self.surf.fill((0,0,0,0))
            self.surf.blit(pygame.transform.flip(self.playerSprite, True, False),(0,0))
        else:
            self.surf.fill((0,0,0,0))
            self.surf.blit(self.playerSprite,(0,0))

    #This method checks if the player is touching a platform 
    #and if it is it will allow it to jump(to stop jumping in mid air)
    def jump(self):
        hits = pygame.sprite.spritecollide(self, allPlatforms, False)
        if hits:
           self.vel.y = -15

    #Checks if the player is contact with any platform and if it is 
    #and if it is it will position them above the platform
    def update(self):
        hits = pygame.sprite.spritecollide(self ,allPlatforms, False)
        if player.vel.y > 0:        
            if hits:
                self.vel.y = 0
                self.pos.y = hits[0].rect.top + 1

    #Checks if the player is in contact with an enemy and returns true
    def collide(self):
        hits = pygame.sprite.spritecollide(self, allEnemies, True)
        if hits:
            self.lives -= 1
            return(True)

    #Checks if the player is in contact with a coin and deletes the coin
    def collect(self):
        hits = pygame.sprite.spritecollide(self, allCoins, True)
        if hits:
            return(True)

    #Gets the x value of the gun on the player sprite
    def getX(self):
        self.x = round(self.pos.x) + 15
    
    #Gets the y value of the gun on the player sprite
    def getY(self):
        self.y = round(self.pos.y) - 22

#Class which will create a bullet that spawns from the players gun
#and will kill enemies on contact
class Bullet(pygame.sprite.Sprite):
    #Creates an instance of the bullet class
    def __init__(self, x, y, flipped):
        super().__init__()
        self.colour = "yellow"
        self.width = 10
        self.height = 7
        self.x = x
        self.y = y
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        #If the value of flipped is positive the player is facing left 
        #if the value of flipped is negative the player is facing right
        self.direction = flipped
        #The velocity of the bullet is applied in the direction the player is facing
        self.vel = 8 * flipped

    #Draws the bullet on the scrren
    def spawnBullet(self,bg):
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(screen,self.colour, self.rect)

    #Checks if the bullet is in contact with an enemy and removes both from the screen
    def collideEnemy(self):
        hits = pygame.sprite.spritecollide(self, allEnemies, True)
        if hits:
            bullets.remove(self)

#Class which create an enemy for all of the platforms and moves it 
#up and down the platform
class Enemy(pygame.sprite.Sprite):
    #Creates an instance of the enemy and sets its attributes
    def __init__(self,x,y,platWidth, platStartx, platEndx):
        super().__init__()
        self.enemySprite = pygame.image.load("greenAlien.png").convert_alpha()
        self.enemySprite = pygame.transform.scale(self.enemySprite, (60,89))
        self.enemySprite2 = pygame.transform.flip(self.enemySprite, True, False)
        self.platWidth = platWidth
        self.platStartx = round(platStartx)
        self.platEndx = round(platEndx)
        self.x = round(x - platWidth/2 + 15)
        self.y = y - 60
        self.surf = self.enemySprite
        self.rect = self.enemySprite.get_rect(center = (self.x,self.y))
        self.flipped = 1

    #Moves the enemy in the direction it is facing
    def move(self):
        if self.flipped == 1:
            if self.x < self.platEndx:
                self.x += 5 
            else:
                self.flipped = -1
        if self.flipped == -1:
            if self.x > self.platStartx:
                self.x -= 5
            else:
                self.flipped = 1
           
    #Flips the enemy into the direction they are moving
    def flip(self):
        if self.flipped == 1:
            self.surf = self.enemySprite
        else:
            self.surf = self.enemySprite2

    #Updates the position of the start and end of the platform 
    #so that the enemy will move up and down it
    def update(self):
        self.platStartx -= player.vel.x + 0.5 * player.acc.x
        self.platEndx -= player.vel.x + 0.5 * player.acc.x
    
#Class which will create coins that the player will be able to collect
class Coin(pygame.sprite.Sprite): 
    #Creates an instance of the coin and sets its attributes
    def __init__(self, x,y):
        super().__init__()
        self.coinSprite = pygame.image.load("coin.png").convert_alpha()
        self.coinSprite = pygame.transform.scale(self.coinSprite, (60,48))
        self.x = x
        self.y = y
        self.surf = self.coinSprite
        self.rect = self.coinSprite.get_rect(center = (self.x,self.y))

    #Updates the coins rect and draws the coin
    def drawCoin(self):
        self.rect = self.coinSprite.get_rect(center = (self.x,self.y))
        screen.blit(self.surf, self.rect)

#Class which creates the hearts which represent the lives
class Hearts(pygame.sprite.Sprite):
    #Imports an image of a heart, scales it and applies it to the surf.
    #A rect is then gotten from the image with a centre from the parameters passed
    def __init__(self, x, y):
        super().__init__()
        self.heartSprite = pygame.image.load("heart.png").convert_alpha()
        self.heartSprite = pygame.transform.scale(self.heartSprite, (62,57))
        self.surf = self.heartSprite
        self.rect = self.heartSprite.get_rect(center = (x,y))
        
    #Draws the heart to the screen
    def drawHeart(self):
        screen.blit(self.surf,self.rect) 
        
#These lines of code import an image of the title of the game 
#and create text for the title of the how to play and game over 
#screen and then gives them both a position
cosmicOdyssey = pygame.image.load("cosmicOdyssey.png")
COCentre = cosmicOdyssey.get_rect(center=(635, 150))
howToPlay = font.render("How To Play", True, (255, 255, 255))
HTPCentre = howToPlay.get_rect(center=(1270/2, 50))
gameOverText = font.render("GAME OVER", True, (255, 225, 225))
gameOverCentre = gameOverText.get_rect(center=(1270/2, 350))

#Creates instance of the button class for each button needed
#parameters need width, height, x, y, text for button and colour
playButton = Button(700,100,285,280,"PLAY", (0,0,255),font)
HTPButton = Button(700,100,285,410,"HOW TO PLAY", (0,0,255),font)
quitButton = Button(700,100,285,540,"QUIT", (0,0,255),font)
backButton = Button(200,70,30,600,"MAIN MENU", (0,0,255),font2)
resumeButton = Button(700,100,285,200,"RESUME", (0,0,255),font)
MMButton = Button(700,100,285,400,"MAIN MENU", (0,0,255),font)
MMButton2 = Button(200,70,1045,50,"MAIN MENU", (0,0,255),font2)
enterButton = Button(500,100,590,500,"ENTER",(0,0,255),font)

#Importing an image, scaling it and getting a rect for the pause button
pauseButton = pygame.image.load("pauseButton.png")
pauseButton = pygame.transform.scale(pauseButton, (85,85))
pauseCentre = pauseButton.get_rect(center = (635,40))

#Creating groups to store all of the platforms, enemies, coins, hearts and bullets
allPlatforms = pygame.sprite.Group()
allEnemies = pygame.sprite.Group()
allCoins = pygame.sprite.Group()
allHearts = pygame.sprite.Group()
bullets = pygame.sprite.Group()

def reDrawWin(bg):
    #Redraws the current background
    screen.blit(bg, (bgX, 0))
    #Redraws the next background
    screen.blit(bg, (bgX2, 0))
    #Redraws the HUD
    screen.blit(HUD,(0,0))
    #Drawinf the pause button on the screen
    screen.blit(pauseButton,pauseCentre)

    #Redraws all platforms
    for platform in allPlatforms:
        platform.rect = platform.surf.get_rect(center=(platform.x,platform.y))
        screen.blit(platform.surf,platform.rect)

    #Draws player on screen
    screen.blit(player.surf,player.rect)
       
    #Draws all enemies on the screen
    for enemy in allEnemies:
        enemy.rect = enemy.surf.get_rect(center=(enemy.x,enemy.y))
        screen.blit(enemy.surf,enemy.rect)
        
    #Draws all of the coins on the screen
    for coin in allCoins:
        coin.drawCoin()

    #Draws all the bullets on the screen
    for bullet in bullets:
        bullet.spawnBullet(bg2)
        
    #Draws all the bullets on the screen
    for heart in allHearts:
        heart.drawHeart()

#Connects to the database and creates a cursor to interact with it.
db = sqlite3.connect("cosmicOdysseyDB.db")
cur = db.cursor()

def database():
    #This lines turns on foriegn keys so that I can have connections between tables
    db.execute("PRAGMA foreign_keys = on")
    #These lines create the tables I need if they don't already exist
    cur.execute("CREATE TABLE IF NOT EXISTS player(playerID PRIMARY KEY, name NOT NULL)")
    cur.execute("CREATE TABLE IF NOT EXISTS leaderboard(lID PRIMARY KEY, playerID NOT NULL, score NOT NULL, FOREIGN KEY(playerID) REFERENCES player(playerID))")
    cur.execute("DROP TABLE IF EXISTS questions")
    cur.execute("CREATE TABLE questions(qNum PRIMARY KEY, question NOT NULL, answer NOT NULL, incAnswer1 NOT NULL, incAnswer2 NOT NULL)")
    
    #The next 12 lines add all of the questions and answers into the table
    cur.execute("INSERT INTO questions values('Q1','What does RAM stand for?', 'Random access memory', 'Real actual memory', 'Read always memory')")
    cur.execute("INSERT INTO questions values('Q2','Where is BIOS stored?', 'ROM', 'CPU', 'RAM')")
    cur.execute("INSERT INTO questions values('Q3','In which stage of the FDE cycle are arithmatic and logic calculations carried out?', 'Execute', 'Fetch', 'Decode')")
    cur.execute("INSERT INTO questions values('Q4','Which tranlator translate high level code into machine code line by line?', 'Interpreter', 'Compiler', 'Asembler')")
    cur.execute("INSERT INTO questions values('Q5','Which sorting algorithm compares two elements and then swaps them if one is bigger than the other?', 'Bubble sort', 'Merge Sort', 'Insertion sort')")
    cur.execute("INSERT INTO questions values('Q6','Which data structure uses last in first out?', 'Stack', 'Queue', 'Tree')")
    cur.execute("INSERT INTO questions values('Q7','What is the name for super fast memory close to the CPU?', 'Cache', 'RAM', 'Hard drive')")
    cur.execute("INSERT INTO questions values('Q8','What is the result of NOT(1 AND 1)?', '0', '1', '2')")
    cur.execute("INSERT INTO questions values('Q9','What compression results in information being lost?', 'Lossy', 'Lossless', 'Lost')")
    cur.execute("INSERT INTO questions values('Q10','In SQL how would you select every field to be returned? ', 'SELECT *', 'SELECT ALL', 'SELECT ^')")
    cur.execute("INSERT INTO questions values('Q11','What is 01000011 in denary?', '67', '72', '75')")
    cur.execute("INSERT INTO questions values('Q12','What is the max number of branches a root in a binary search can have?', '2', '1', '3')")
        
    #Commits the changes to the database
    db.commit()

#Calling the database method
database()

#These are flags which determine whether some sections of code run
running = True #The program will continue running until set to false
neverStarted = True #Will only run a piece a code if it is at the start of a level
done = False #Will only run if the player hasn't clicked the enter button on leaderboard page

#Variables that need to be declared before main loop runs
userName = ""
randomAssign1 = 0
randomAssign2 = 0
randomAssign3 = 0
questionsCorrect = 0

#The main body will keep running while running equals True
while running: 
    #Will close the program when the X is clicked
    events = pygame.event.get()
    for event in events:
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

        #These if statements check if the player's 
        #cursor are above a button when they click 
        #and change the state or quit accordingly
        if event.type == MOUSEBUTTONDOWN and state == menu:
            if playButton.rect.collidepoint(event.pos): #play button on main menu
                state = quiz  
        if event.type == MOUSEBUTTONDOWN and state == menu:
            if HTPButton.rect.collidepoint(event.pos): #how to play button on main menu
                state = HTP
        if event.type == MOUSEBUTTONDOWN and state == menu:
            if quitButton.rect.collidepoint(event.pos): #quit button on main menu
                pygame.quit()
                sys.exit()
        if event.type == MOUSEBUTTONDOWN :
            if backButton.rect.collidepoint(event.pos): #main menu button on how to play screen
                state = menu
        if event.type == MOUSEBUTTONDOWN and state == game:
            if pauseCentre.collidepoint(event.pos): #pause button on game screen
                state = pause
        if event.type == MOUSEBUTTONDOWN and state == pause:
            if resumeButton.rect.collidepoint(event.pos): #resume button on pause screen
                state = game    
        if event.type == MOUSEBUTTONDOWN and state == pause:
            if MMButton.rect.collidepoint(event.pos): #main menu button on pause screen
                state = menu  
        if event.type == MOUSEBUTTONDOWN and state == leaderboard:
            if MMButton2.rect.collidepoint(event.pos): #main menu button on leaderboard screen
                state = menu
        if event.type == MOUSEBUTTONDOWN and state == leaderboard and done == False:
            if enterButton.rect.collidepoint(event.pos): #Enter button on leaderboard screen
                #Checks if the name is already in the player table
                cur.execute("SELECT * FROM player WHERE name = ?", [userName])
                result = cur.fetchone()
                #If the username is not in table
                if result == None:
                    #Gets all of the records from the player and leaderboard table
                    cur.execute("SELECT * FROM player")
                    numOfPlayer = cur.fetchall()
                    cur.execute("SELECT * FROM leaderboard")
                    numOfLeaderboard = cur.fetchall()
                    #Creates two arrays that hold all of the data to be inserted into each table
                    playerInsert = [("P" + str(len(numOfPlayer)+1)),userName]
                    leaderboardInsert = [("L" + str(len(numOfLeaderboard)+1)),("P" + str(len(numOfPlayer)+1)),score]
                    #Inserts the data into the tables
                    cur.execute("INSERT INTO player values(?,?)",playerInsert)
                    cur.execute("INSERT INTO leaderboard values(?,?,?)", leaderboardInsert)
                
                #If the username is in in table
                else:   
                    #Gets the player ID from the player table
                    cur.execute("SELECT playerID FROM player WHERE name = ?",[userName])
                    PID = cur.fetchone()[0]
                    #Gets the number of records in the leaderboard table
                    cur.execute("SELECT * FROM leaderboard")
                    numOfLeaderboard = cur.fetchall()
                    #Creates an array of data that gets added to the leaderboard table
                    leaderboardInsert = [("L" + str(len(numOfLeaderboard)+1)),PID,score]
                    cur.execute("INSERT INTO leaderboard values(?,?,?)", leaderboardInsert)

                #Sets flag to true so player cannot enter the name multiple times to database
                done = True
                db.commit()

    #Goes to Main Menu
    if state == menu:
        #Displays background and title 
        screen.blit(bg,(0, 0))
        screen.blit(cosmicOdyssey, COCentre)
        
        #Draws these buttons on the screen
        playButton.drawButton(bg)
        HTPButton.drawButton(bg)
        quitButton.drawButton(bg)
        
        #Sets this flag to true so a new questions will be fetched from the database
        newQ = True
        #Sets this flag to false so that a new level is generated
        gameStarted = False

    #Goes to How To Play Page
    elif state == HTP:
        #Displays background, how to play text and back button
        screen.fill((255,255,255))
        screen.blit(bg2,(0, 0))
        screen.blit(howToPlay, HTPCentre)
        backButton.drawButton(screen)
        
    #Goes to Game Over Screen
    elif state == gameOver:
        #Fills the screen red and adds the game over text and 
        #then waits a few seconds and goes to the leaderboard screen
        screen.fill("red")
        screen.blit(gameOverText, gameOverCentre) 
        pygame.display.flip()
        time.sleep(5)
        state = leaderboard
        
    #Goes to pause screen
    elif state == pause:
        #Fills the screen and displays the resume and main menu buttons
        screen.fill((0,0,0))
        resumeButton.drawButton(screen)
        MMButton.drawButton(screen)

    #Goes to leaderboard screen
    elif state == leaderboard:
        #Fills the screen and draws the enter button
        screen.fill("gold2")
        enterButton.drawButton(screen)
        MMButton2.drawButton(screen)

        #Allows the user to enter a name as long as it is less than 10 characters
        if len(userName) < 10:
            for event in events:
                    if event.type == pygame.KEYDOWN:
                        #Excludes all the non character, number and symbol keys
                        if event.key != pygame.K_BACKSPACE and event.key != pygame.K_TAB and event.key != pygame.K_CLEAR and event.key != pygame.K_RETURN and event.key != pygame.K_PAUSE and event.key != pygame.K_ESCAPE and event.key != pygame.K_DELETE and event.key != pygame.K_KP0 and event.key != pygame.K_KP1 and event.key != pygame.K_KP2 and event.key != pygame.K_KP3 and event.key != pygame.K_KP4 and event.key != pygame.K_KP5 and event.key != pygame.K_KP6 and event.key != pygame.K_KP7 and event.key != pygame.K_KP8 and event.key != pygame.K_KP9 and event.key != pygame.K_KP_ENTER  and event.key != pygame.K_UP and event.key != pygame.K_DOWN and event.key != pygame.K_LEFT and event.key != pygame.K_RIGHT and event.key != pygame.K_INSERT and event.key != pygame.K_END and event.key != pygame.K_HOME and event.key != pygame.K_PAGEUP and event.key != pygame.K_PAGEDOWN and event.key != pygame.K_F1 and event.key != pygame.K_F2 and event.key != pygame.K_F3 and event.key != pygame.K_F4 and event.key != pygame.K_F5 and event.key != pygame.K_F6 and event.key != pygame.K_F7 and event.key != pygame.K_F8 and event.key != pygame.K_F9 and event.key != pygame.K_F10 and event.key != pygame.K_F11 and event.key != pygame.K_F12 and event.key != pygame.K_F13 and event.key != pygame.K_F14 and event.key != pygame.K_F15 and event.key != pygame.K_NUMLOCK and event.key != pygame.K_CAPSLOCK and event.key != pygame.K_SCROLLOCK and event.key != pygame.K_RSHIFT and event.key != pygame.K_LSHIFT and event.key != pygame.K_RCTRL and event.key != pygame.K_LCTRL and event.key != pygame.K_RALT and event.key != pygame.K_LALT and event.key != pygame.K_RMETA and event.key != pygame.K_LMETA and event.key != pygame.K_RSUPER and event.key != pygame.K_LSUPER and event.key != pygame.K_MODE and event.key != pygame.K_HELP and event.key != pygame.K_PRINT and event.key != pygame.K_SYSREQ and event.key != pygame.K_BREAK and event.key != pygame.K_MENU and event.key != pygame.K_POWER and event.key != pygame.K_EURO:     
                            userName += chr(event.key)
                            userName = userName.upper()
    
        #Removes the last character when the backspace is clicked
        if len(userName) != 0:
            for event in events:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE:
                        userName = userName[:-1]
                    
        #Displays the username they are typing to the user
        nameText = ("Username: " + userName)
        nameDisplay = font.render(nameText, True, (0, 0, 225))  
        nameCentre = nameDisplay.get_rect(center=(825, 325))
        screen.blit(nameDisplay,nameCentre)
        
        #Displays the text leaderboard on the screen above where the names and scores are displayed
        leaderboardDisplay = font.render("Leaderboard", True, (0, 0, 225))
        leaderboardCentre = leaderboardDisplay.get_rect(center=(200, 100))
        screen.blit(leaderboardDisplay,leaderboardCentre)
        
        #sets j to either 10 or the number of elements in the table if it is less
        cur.execute("SELECT * FROM leaderboard")
        numOfLeaderboard = cur.fetchall()
        if len(numOfLeaderboard) < 10:
            j = len(numOfLeaderboard)
        else: 
            j = 10

        #Displays the top 10(or j) players and their score
        for i in range(0, j):
            cur.execute("SELECT playerID FROM leaderboard ORDER BY score DESC")
            playerID = cur.fetchall()[i][0]
            cur.execute("SELECT name FROM player WHERE playerID = ?", [playerID])
            leaderboardName = cur.fetchone()[0]
            cur.execute("SELECT score FROM leaderboard ORDER BY score DESC")
            leaderboardScore = cur.fetchall()[i][0]
            
            #Displays the name and score of the player in the table
            leaderboardPosText = (str(i+1) + ". " + leaderboardName + ": " + str(leaderboardScore))
            leaderboardPosDisplay = font2.render(leaderboardPosText, True, (0, 0, 225))
            leaderboardPosCentre = leaderboardPosDisplay.get_rect(center=(200, i*50+175))
            screen.blit(leaderboardPosDisplay,leaderboardPosCentre)

    #Goes to the quiz screen
    elif state == quiz:
        screen.fill("crimson")
        #Gets the number of questions and generates a random number to correspond to a question 
        cur.execute("SELECT * FROM questions")
        numOfQuestion = len(cur.fetchall())
        if newQ == True:
            x = random.randint(1,numOfQuestion)
            #Resetting the values of these variables so that when a new question
            #is retrieved the answers are put in different places 
            randomAssign1 = 0
            randomAssign2 = 0
            randomAssign3 = 0
            
        #Retrieves the question and all of its possible answers from questions table
        randQ = ("Q" + str(x))
        cur.execute("SELECT question FROM questions WHERE qNum = ?", [randQ])
        question = cur.fetchone()[0]
        cur.execute("SELECT answer FROM questions WHERE qNum = ?", [randQ])
        answer = cur.fetchone()[0]
        cur.execute("SELECT incAnswer1 FROM questions WHERE qNum = ?", [randQ])
        incAnswer1 = cur.fetchone()[0]
        cur.execute("SELECT incAnswer2 FROM questions WHERE qNum = ?", [randQ])
        incAnswer2 = cur.fetchone()[0]
        
        #Displays the question on the screen
        questionDisplay = font4.render(question, True, (225, 225, 0))  
        questionCentre = questionDisplay.get_rect(center=(635, 200))
        screen.blit(questionDisplay,questionCentre)
        
        #Randomly assigns the answers to a random button 
        #so the corret answers is not always in the same place 
        if newQ == True:
            while randomAssign1 == randomAssign2 or randomAssign1 == randomAssign3 or randomAssign2 == randomAssign3:
                randomAssign1 = random.randint(0,2)
                randomAssign2 = random.randint(0,2)
                randomAssign3 = random.randint(0,2)
            #sets flag to false so a new question will not be gotten   
            newQ = False

        #Draws the buttons with the answers on the screen.
        answers = [answer, incAnswer1, incAnswer2]
        ans1 = Button(300,200,87,400,answers[randomAssign1],(0,0,255),font4)
        ans2 = Button(300,200,487,400,answers[randomAssign2],(0,0,255),font4)
        ans3 = Button(300,200,887,400,answers[randomAssign3],(0,0,255),font4)
        ans1.drawButton(screen)
        ans2.drawButton(screen)
        ans3.drawButton(screen)

        #Will check what button the player is clicking and will add one to 
        #questionsCorrect if they are correct and will get anew question
        events = pygame.event.get(eventtype=MOUSEBUTTONDOWN)
        for event in events:
            #Checks which button is correct
            if answers[randomAssign1] == answer:
                if ans1.rect.collidepoint(event.pos):
                    questionsCorrect += 1
                    newQ = True
                elif ans2.rect.collidepoint(event.pos) or ans3.rect.collidepoint(event.pos):
                    newQ = True
            elif answers[randomAssign2] == answer:               
                if ans2.rect.collidepoint(event.pos):
                    questionsCorrect += 1  
                    newQ = True
                elif ans1.rect.collidepoint(event.pos) or ans3.rect.collidepoint(event.pos):
                    newQ = True
            elif answers[randomAssign3] == answer:
                if ans3.rect.collidepoint(event.pos): 
                    questionsCorrect += 1  
                    newQ = True
                elif ans1.rect.collidepoint(event.pos) or ans2.rect.collidepoint(event.pos):
                    newQ = True

        if questionsCorrect == 2:
            state = game

    #Goes to main game 
    elif state == game:
        if gameStarted == False:
            #Empties the groups of sprites
            allPlatforms.empty()
            allEnemies.empty()
            allCoins.empty()
            #Redraws the current background
            screen.blit(bg, (bgX, 0))
            #Redraws the next background
            screen.blit(bg, (bgX2, 0))
            #Blits the HUD to the screen
            screen.blit(HUD,(0,0))
            
            #Reseting the numbers of questions answered to 0 so that 
            #player restarts the level they will be asked more questions  
            questionsCorrect = 0

            #Changing the colour for the platforms
            colour = random.randint(0,255),random.randint(0,255),random.randint(0,255)
            
            #Generates the platforms each with different widths and adds
            #them to a group of all sprites and a group of all platforms
            for i in range(1,25):
                x = 635*i
                y = random.randint(300,500)
                platWidth = random.randint(350,450)
                platStartx = x - platWidth/2
                platEndx = x + platWidth/2

                p1 = Platform(x,y,platWidth, 30,colour)
                allPlatforms.add(p1)
                #For each platform, except the first one, an enemy and coin are created
                if i != 1:
                    enemy = Enemy(x, y, platWidth, platStartx, platEndx)
                    allEnemies.add(enemy)
                    coin = Coin(random.randint(round(platStartx),round(platEndx)),y-45)
                    allCoins.add(coin)
                    coin.drawCoin()

            #Creates an end platform for the level
            endY = random.randint(300,500)
            endWidth = random.randint(350,450)
            end = Platform(635*25,endY,endWidth, 30, "blue")
            end2 = Platform(635*25+0.5*endWidth,endY-110, 30, 250,"red")
            allPlatforms.add(end)
            allPlatforms.add(end2)

            #Creates an instance of the player class
            player = Player()
            
            #Creates 3 instances of the hearts class and adds them to the all hearts group
            life1 = Hearts(1230,40)
            life2 = Hearts(1160,40)
            life3 = Hearts(1090,40)
            allHearts.add(life1)
            allHearts.add(life2)
            allHearts.add(life3)
            
            #Creates a timer with the default value of 100
            #and a counter to count the number of iterations 
            #of the loop before the timer decreases
            timer = 100
            count = 0
            
            if neverStarted == True:
                #Creating the score with a default value of 0
                score = 0
                
            #A flag to check if no levels have been played in this run
            neverStarted = False
            
            #Sets gameStarted to true so this if statement is ran once per level
            gameStarted = True

        #For every 60 iterations of the loop the timer will decrease once
        if count == 60:
            timer = timer - 1
            count = 0
            
        #Creates/updates the timer and the score tracker to the current time and score
        #and creates a rect for them
        timerText = ("Timer: " + str(timer))
        timerDisplay = font3.render(timerText, True, (255, 225, 225))
        timerCentre = timerDisplay.get_rect(midleft=(25, 25))
        scoreText = ("Score: " + str(score))
        scoreDisplay = font3.render(scoreText, True, (255, 225, 225))
        scoreCentre = scoreDisplay.get_rect(midleft=(185, 25))
        
        #Blits the timer and score tracker to the screen
        HUD.fill((0,0,0,0))
        HUD.blit(timerDisplay, timerCentre)
        HUD.blit(scoreDisplay, scoreCentre)
        
        #Goes to the game over screen if the timer reaches 0
        if timer <= 0:
            state = gameOver

        #Will go to game over screen if you fall out of screen
        if player.pos.y > 700:
            state = gameOver
            
        #Goes to the game over screen if all lives are lost
        if player.lives == 0:
            state = gameOver
            
        #Will keep the player in the middle of the screen
        if player.pos.x >= 635 or player.pos.x <= 635:
            player.pos.x = 635
            
        #When the player reaches the end platform the time remaining 
        #is added to the score and a new level is generated
        hits = pygame.sprite.collide_rect(player, end)
        if hits:
            score = score + timer
            gameStarted = False
            state = game
                     
        #Updates the x value of the background to keep up with player movement
        bgX -= player.vel.x +0.5 * player.acc.x + 3
        #Updates the x value of the next background to keep up with player movement
        bgX2 -= player.vel.x +0.5 * player.acc.x + 3

        #Scrolls the platforms as the player moves
        for platform in allPlatforms:
            platform.x -= player.vel.x

        #Scrolls the coins as the player moves
        for coin in allCoins:
            coin.x -= player.vel.x            
        
        #If the value becomes negative then it is reset
        if bgX < bg2.get_width() * -1:
            bgX = bg2.get_width()
        #If the value becomes negative then it is reset    
        if bgX2 < bg2.get_width() * -1:
            bgX2 = bg2.get_width()        
                    
        #Retrieves the players current x and y
        player.getX()
        player.getY()

        #Will update the bullets position as long as it is within the window
        #otherwise it is removed 
        for bullet in bullets:
            if bullet.x < 1270 and bullet.x > 0:
                bullet.x = bullet.x + bullet.vel
            else:
                bullets.remove(bullet)        
                        
        #If the player clicks the up arrow or W the jump method is called
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP or event.key == pygame.K_w:
                    player.jump()
        
        #If the player clicks the spacebar a bullet object is added to the bullets list
        #and then is drawn to screen in redraw method on line 342
                elif event.key == pygame.K_SPACE:
                    #Only allows a bullet to be added to the list if there are fewer than 3 on screen
                    if len(bullets) < 3:
                        bullets.add(Bullet(player.x,player.y,player.flipped))
                        
        #Calls the move, flip, update, collect and collide methods for the player
        player.move()
        player.flip()
        player.update()
        #When the collect method is called it may return true if there is a 
        #collision and will add 10 to the score
        ifCollect = player.collect()
        if ifCollect == True:
            score = score + 10
        #When the collide method is called it may return true if there is a 
        #collision and will remove a heart from the screen.
        ifCollide = player.collide()
        if ifCollide == True:
            if len(allHearts) == 3:
                allHearts.remove(life3)  
            else:
                allHearts.remove(life2)
                
        #Calls the collideEnemy method for each bullet
        for bullet in bullets:
            bullet.collideEnemy()

        #Calls the move,flip and update method for each enemy
        for enemy in allEnemies:
           enemy.move()
           enemy.flip()
           enemy.update()

        #all sprites, objects and the background are redrawn on screen
        reDrawWin(bg2)
        count = count + 1

    pygame.display.flip()
    FramePerSec.tick(FPS)
    
'''        
                for row in cur.execute("SELECT * FROM player"):
                    print(row)
                for row in cur.execute("SELECT * FROM leaderboard"):
                    print(row)
                    
                    
                #colour = [platColour,0,0]
                #colour[randomAssign1],colour[randomAssign2],colour[randomAssign3]))
#Increasing the level number
            level += 1
            platColour = platColour-level*5
            if platColour <= 0: 
                platColour = 0

            randomAssign1 = 0
            randomAssign2 = 0
            randomAssign3 = 0                
            while randomAssign1 == randomAssign2 or randomAssign1 == randomAssign3 or randomAssign2 == randomAssign3:
                randomAssign1 = random.randint(0,2)
                randomAssign2 = random.randint(0,2)
                randomAssign3 = random.randint(0,2)
                

        ###///not part of the program
        if h == True:            
            for i in range(0, len(numOfLeaderboard)):
                cur.execute("SELECT playerID FROM leaderboard ORDER BY score DESC")
                playerID = cur.fetchall()[i][0]
                cur.execute("SELECT name FROM player WHERE playerID = ?", [playerID])
                leaderboardName = cur.fetchone()[0]
                cur.execute("SELECT score FROM leaderboard ORDER BY score DESC")
                leaderboardScore = cur.fetchall()[i][0]
            
                print(leaderboardName, leaderboardScore)
            
                h = False
                '''