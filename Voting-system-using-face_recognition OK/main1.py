# online voting system using face_recognition
import cv2
import numpy as np
import face_recognition
import os
# kivy framework for app development
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.properties import ObjectProperty
from kivy.lang import Builder
from kivy.uix.popup import Popup
from kivy.uix.floatlayout import FloatLayout
# pandas to work with csv file
import sqlite3
import pandas as pd

def create_database():
    connection = sqlite3.connect("voter_data.db")
    cursor = connection.cursor()
    
    # Creating a table to store voter information
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS voters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            voting_id TEXT,
            username TEXT,
            age INTEGER,
            city TEXT,
            state TEXT
        )
    ''')

    # Creating a table to store voted candidates
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS voted_candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS nominees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER,
            party_name TEXT,
            ward_no INTEGER,
            symbol TEXT,
            vote_count INTEGER DEFAULT 0
        )
    ''')
    connection.commit()
    connection.close()

# class to call the popup function
class PopupWindow(Widget):
    def btn(self):
        popFun()
        popFun2()
        popFun3()
        popFun4()

# classes to build GUI for a popup window
class P(FloatLayout):
    pass

class P1(FloatLayout):
    pass

class P2(FloatLayout):
    pass

class P3(FloatLayout):
    pass

# function that displays the content
def popFun():
    show = P()
    window = Popup(title="popup", content=show, size_hint=(None, None), size=(300, 300))
    window.open()

def popFun2():
    show = P1()
    window = Popup(title="popup", content=show, size_hint=(None, None), size=(300, 300))
    window.open()

def popFun3():
    show = P2()
    window = Popup(title="popup", content=show, size_hint=(None, None), size=(300, 300))
    window.open()

def popFun4():
    show = P3()
    window = Popup(title="popup", content=show, size_hint=(None, None), size=(300, 300))
    window.open()

# class for Home page of the app adn navigate to desired window
class homeWindow(Screen):
    def display(self):
        sm.current = 'login'

    def display1(self):
        sm.current = 'voter'

# class to allow admin to login
class adminloginWindow(Screen):
    username = ObjectProperty(None)
    pwd = ObjectProperty(None)

    def validate1(self):
        if self.username.text != "admin" or self.pwd.text != "admin":
            popFun()
        else:
            sm.current = 'signup'
        
    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "home"

class signupWindow(Screen):
    name2 = ObjectProperty(None)
    voting = ObjectProperty(None)
    username = ObjectProperty(None)
    age = ObjectProperty(None)
    city = ObjectProperty(None)
    state = ObjectProperty(None)

    def signupbtn(self):
        connection = sqlite3.connect("voter_data.db")
        cursor = connection.cursor()
        cursor.execute('''
            INSERT INTO voters (name, voting_id, username, age, city, state)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (self.name2.text, self.voting.text, self.username.text, int(self.age.text), self.city.text, self.state.text))
        connection.commit()
        connection.close()
        users = pd.read_csv('voter_info.csv')
        a = int(self.age.text)
        if self.name2.text != "":
            if self.username.text not in users['username'].unique() and a > 18 and self.voting.text not in users['Voting_id'].unique():
                user = pd.DataFrame([[self.name2.text, self.voting.text, self.username.text, self.age.text,
                                      self.city.text, self.state.text]],
                                    columns=['Name', 'Voting_id', 'username', 'age', 'city', 'state'])
                user.to_csv('voter_info.csv', mode='a', header=False, index=False)
                name14 = self.username.text
                self.name2.text = ""
                self.voting.text = ""
                self.username.text = ""
                self.age.text = ""
                self.city.text = ""
                self.state.text = ""
                self.ids.over.text = f'look towards the camera and kindly wait'
                path = 'images'
                cap = cv2.VideoCapture(0)
                i = 0
                b = 1
                while b == 1:
                    b = 0
                    ret, frame = cap.read()
                    if not ret:
                        break
                    cv2.imwrite(os.path.join(path, name14 + ".jpg"), frame)
                    i += 1
                cap.release()
                cv2.destroyAllWindows()
                sm.current = 'useradded'
            else:
                if a < 18:
                    popFun2()
                else:
                    popFun3()
        else:
            popFun()

    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "home"

# class for logging in as voter and casting vote
class voterloginWindow(Screen):
    name5 = ObjectProperty(None)
    v_id = ObjectProperty(None)
    def validate1(self, users):
        print("Login button clicked.")
        if self.name5.text not in users['username'].unique():
            popFun()
        else:
            str1 = users.loc[users['username'] == self.name5.text]
            x = str1.iat[0, 1]
            if self.name5.text not in users['username'].unique() or x not in users['Voting_id'].unique():
                popFun()
            else:
                if x == self.v_id.text:
                    voters = pd.read_csv('voted_candidates.csv')
                    if self.name5.text not in voters['username'].unique():
                        path = 'images'
                        images = []
                        personName = []
                        myList = os.listdir(path)
                        for cu_img in myList:
                            current_Img = cv2.imread(f'{path}/{cu_img}')
                            images.append(current_Img)
                            personName.append(os.path.splitext(cu_img)[0])
                        def faceEncodings(images):
                            encodeList = []
                            for img in images:
                                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                                encode = face_recognition.face_encodings(img)[0]
                                encodeList.append(encode)
                            return encodeList
                        encodeListKnown = faceEncodings(images)
                        cap = cv2.VideoCapture(0)
                        a = True
                        while a:
                            ret, frame = cap.read()
                            faces = cv2.resize(frame, (0, 0), None, 0.25, 0.25)
                            faces = cv2.cvtColor(faces, cv2.COLOR_BGR2RGB)
                            a = False
                            faceCurrentFrame = face_recognition.face_locations(faces)
                            encodesCurrentFrame = face_recognition.face_encodings(faces, faceCurrentFrame)
                            for encodeFace, faceLoc in zip(encodesCurrentFrame, faceCurrentFrame):
                                matches = face_recognition.compare_faces(encodeListKnown, encodeFace)
                                faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
                                matchIndex = np.argmin(faceDis)
                                if matches[matchIndex]:
                                    name = personName[matchIndex]
                                    if name not in users['username'].unique() or name != self.name5.text:
                                        popFun()
                                    else:
                                        voters = pd.DataFrame([[self.name5.text]], columns=['username'])
                                        voters.to_csv('voted_candidates.csv', mode='a', header=False, index=False)
                                        connection = sqlite3.connect("voter_data.db")
                                        cursor = connection.cursor()
                                        cursor.execute('''
                                            INSERT INTO voted_candidates (username)
                                            VALUES (?)
                                        ''', (self.name5.text,))
                                        connection.commit()
                                        connection.close()
                                        sm.current = 'logdata'
                                        self.name5.text = ""
                                        self.v_id.text = ""
                                    y1, x2, y2, x1 = faceLoc
                                    y1, x2, y2, x1 = y1 * 4, x2 * 4, y2 * 4, x1 * 4
                                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255), 2)
                                cv2.imshow("Camera", frame)
                                if cv2.waitKey(100) == 13:
                                    break

                        cap.release()
                        cv2.destroyAllWindows()
                    else:
                        popFun4()
                else:
                    popFun()
            # -----------------------------------------DataBase stored files code ---------------------------------------------------------
        connection = sqlite3.connect("voter_data.db")
        cursor = connection.cursor()

        # Fetching data from the voters table
        cursor.execute('SELECT * FROM voters WHERE username = ?', (self.name5.text,))
        user_data = cursor.fetchone()
        connection.close()

        if user_data is None or user_data[2] != self.v_id.text:
            pass
    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "home"

# class to display user added result
class useraddedWindow(Screen):
    pass
    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "home"

# class to show final voted result
class finalWindow(Screen):
    def final1(self):
        sm.current = 'home'

# class for managing screens
class windowManager(ScreenManager):
    pass

# kv file
kv = Builder.load_file('bg1.kv')
sm = windowManager()

# reading all the data stored
create_database()
users = pd.read_csv('voter_info.csv')
sm.add_widget(homeWindow(name='home'))
sm.add_widget(adminloginWindow(name='login'))
sm.add_widget(signupWindow(name='signup'))
sm.add_widget(voterloginWindow(name='voter'))
sm.add_widget(finalWindow(name='final'))
sm.add_widget(useraddedWindow(name='useradded'))


# class that builds gui
class loginMain(App):
    def build(self):
        return sm
    
    def on_start(self):
        sm.get_screen('voter').validate1(users)

    def load_users(self):
        self.users = pd.read_csv('voter_info.csv')

# driver function to run the app
if __name__ == "__main__":
    app = loginMain()
    app.load_users()
    app.run()
