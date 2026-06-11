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
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.boxlayout import BoxLayout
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
    window = Popup(title="popup", content=show,
                   size_hint=(None, None), size=(300, 300))
    window.open()

def popFun2():
    show = P1()
    window = Popup(title="popup", content=show,
                   size_hint=(None, None), size=(300, 300))
    window.open()

def popFun3():
    show = P2()
    window = Popup(title="popup", content=show,
                   size_hint=(None, None), size=(300, 300))
    window.open()

def popFun4():
    show = P3()
    window = Popup(title="popup", content=show,
                   size_hint=(None, None), size=(300, 300))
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

    # function to check username and password of the admin
    def validate1(self):
        if self.username.text != "admin" or self.pwd.text != "admin":
            popFun()
        else:
            sm.current = 'signup'
        
    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "home"

# class to accept sign up info from the admin of the voter to be able to vote
class signupWindow(Screen):
    name2 = ObjectProperty(None)
    voting = ObjectProperty(None)
    username = ObjectProperty(None)
    age = ObjectProperty(None)
    city = ObjectProperty(None)
    state = ObjectProperty(None)

    # function to add the voter and save its image for face verification using opencv
    def signupbtn(self):
#---------------------------------Database stored code----------------------------------------------------
        connection = sqlite3.connect("voter_data.db")
        cursor = connection.cursor()

        # Inserting data into the voters table
        cursor.execute('''
            INSERT INTO voters (name, voting_id, username, age, city, state)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (self.name2.text, self.voting.text, self.username.text, int(self.age.text), self.city.text, self.state.text))
        connection.commit()
        connection.close()
        #-------------------------------------------------------------------------------------------------
        # csv files stored code 
        users = pd.read_csv('voter_info.csv')
        a = int(self.age.text)
        # creating a DataFrame of the info
        if self.name2.text != "":
            # checking whether the admin gives correct details of the voter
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
                # setting the path of the folder where images are stored
                path = 'images'
                # real time face capture for face verification while voting
                # capturing image from webcam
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
            # if values are empty or invalid show pop up
            popFun()

    def navigate_to_add_nominee(self):
        sm.current = 'add_nominee'

    def view_results(self):
        self.show_results()

    def show_results(self):
        connection = sqlite3.connect("voter_data.db")
        cursor = connection.cursor()
        cursor.execute('''
            SELECT name, party_name, ward_no, symbol, vote_count
            FROM nominees
            ORDER BY vote_count DESC
        ''')
        result_data = cursor.fetchall()
        connection.close()

        # Create a GridLayout for the table layout
        result_layout = GridLayout(cols=5, spacing=25, size_hint_y=None)
        result_layout.bind(minimum_height=result_layout.setter('height'))

        # Add headers to the table
        headers = ['Name', 'Party', 'Ward No', 'Symbol', 'Votes']

        for _ in headers:
            result_layout.add_widget(Label(size_hint_y=None, height=10))

        for header in headers:
            result_layout.add_widget(Label(text=header, font_size=16, bold=True))

        # Add data rows to the table
        for nominee in result_data:
            for info in nominee:
                result_layout.add_widget(Label(text=str(info), font_size=14))

        # Create a ScrollView to handle scrolling if the content exceeds the screen size
        scroll_view = ScrollView(size_hint=(None, None), size=(700, 300))
        scroll_view.add_widget(result_layout)

        # Create the final Popup with the ScrollView
        result_popup = Popup(title="Election Results", size_hint=(None, None), size=(700, 300))
        result_popup.content = scroll_view
        result_popup.content.pos_hint = {'top': 1}
        result_popup.open()

    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "home"

# class for logging in as voter and casting vote
class voterloginWindow(Screen):
    name5 = ObjectProperty(None)
    v_id = ObjectProperty(None)
    # function to verify voter has registered or not
    def validate1(self, users):
        print("Login button clicked.")

        # -----------------------------------------csv stored files code ---------------------------------------------------------
        if self.name5.text not in users['username'].unique():
            popFun()
        else:
            # getting voting id of the person who is trying to login
            str1 = users.loc[users['username'] == self.name5.text]
            x = str1.iat[0, 1]
            if self.name5.text not in users['username'].unique() or x not in users['Voting_id'].unique():
                # invalid username or voting id
                popFun()
            else:
                # if person enters the respective voting id allow login
                if x == self.v_id.text:
                    voters = pd.read_csv('voted_candidates.csv')
                    # if not voted once
                    if self.name5.text not in voters['username'].unique():
                        path = 'images'
                        images = []
                        # creating a list to store the person's name of respective images
                        personName = []
                        # giving path to access images from folder
                        myList = os.listdir(path)
                        # to check images in the list and append to images list
                        for cu_img in myList:
                            current_Img = cv2.imread(f'{path}/{cu_img}')
                            images.append(current_Img)
                            # extract the person's name for the current image
                            personName.append(os.path.splitext(cu_img)[0])

                        # after marking the face embeddings storing it to compare
                        def faceEncodings(images):
                            # list to store unique faces
                            encodeList = []
                            for img in images:
                                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                                encode = face_recognition.face_encodings(img)[0]
                                encodeList.append(encode)
                            return encodeList

                        # after encoding the faces
                        encodeListKnown = faceEncodings(images)
                        # take the image of the voter
                        cap = cv2.VideoCapture(0)
                        a = True
                        while a:
                            # frame the image from the webcam
                            ret, frame = cap.read()
                            faces = cv2.resize(frame, (0, 0), None, 0.25, 0.25)
                            # image is in BGR convert it to RGB
                            faces = cv2.cvtColor(faces, cv2.COLOR_BGR2RGB)
                            # ending the loop once detected
                            a = False
                            # making an object of the functions
                            faceCurrentFrame = face_recognition.face_locations(faces)
                            encodesCurrentFrame = face_recognition.face_encodings(faces, faceCurrentFrame)
                            # matching and taking the image
                            for encodeFace, faceLoc in zip(encodesCurrentFrame, faceCurrentFrame):
                                matches = face_recognition.compare_faces(encodeListKnown, encodeFace)
                                faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
                                # checking if the image has been correctly verified to the index
                                matchIndex = np.argmin(faceDis)
                                if matches[matchIndex]:
                                    name = personName[matchIndex]
                                    # if does not match show to the same user then show a warning
                                    if name not in users['username'].unique() or name != self.name5.text:
                                        popFun()
                                    else:
                                        # adding the user to voted csv so that he cannot vote again
                                        voters = pd.DataFrame([[self.name5.text]], columns=['username'])
                                        voters.to_csv('voted_candidates.csv', mode='a', header=False, index=False)

                                        # -----------------------------------------DataBase stored files code ---------------------------------------------------------
                                        connection = sqlite3.connect("voter_data.db")
                                        cursor = connection.cursor()

                                        # Inserting data into the voted_candidates table
                                        cursor.execute('''
                                            INSERT INTO voted_candidates (username)
                                            VALUES (?)
                                        ''', (self.name5.text,))
                                        connection.commit()
                                        connection.close()
                                        # -------------------------------------------------------------------------------------------------
                                        # switching the current screen to display validation result
                                        sm.current = 'logdata'
                                        # reset TextInput widget
                                        self.name5.text = ""
                                        self.v_id.text = ""
                                    # showing a frame around the face for the user
                                    y1, x2, y2, x1 = faceLoc
                                    y1, x2, y2, x1 = y1 * 4, x2 * 4, y2 * 4, x1 * 4
                                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255), 2)
                                # camera frame access to detect face
                                cv2.imshow("Camera", frame)
                                if cv2.waitKey(100) == 13:
                                    break

                        cap.release()
                        cv2.destroyAllWindows()
                    else:
                        # pop warning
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

#------------------------------Add Nominees in Admin --------------------------
class addNomineeWindow(Screen):
    nominee_name = ObjectProperty(None)
    age = ObjectProperty(None)
    party_name = ObjectProperty(None)
    ward_no = ObjectProperty(None)
    symbol = ObjectProperty(None)
    nominee_list = ObjectProperty(None)  

    def add_nominee(self):
        nominee_name_text = self.nominee_name.text
        nominee_age = int(self.age.text)
        party_name = self.party_name.text
        ward_no = int(self.ward_no.text)
        symbol = self.symbol.text

        connection = sqlite3.connect("voter_data.db")
        cursor = connection.cursor()
        cursor.execute('''
            INSERT INTO nominees (name, age, party_name, ward_no, symbol)
            VALUES (?, ?, ?, ?, ?)
        ''', (nominee_name_text, nominee_age, party_name, ward_no, symbol))
        cursor.execute('''
            UPDATE nominees
            SET vote_count = 0
            WHERE name = ? AND party_name = ? AND ward_no = ? AND symbol = ?
        ''', (nominee_name_text, party_name, ward_no, symbol))
        connection.commit()
        connection.close()

        # Clear input fields after adding a nominee
        self.nominee_name.text = ""
        self.age.text = ""
        self.party_name.text = ""
        self.ward_no.text = ""
        self.symbol.text = ""

         # Refresh the nominee list
        self.refresh_nominee_list(self)

    def refresh_nominee_list(self, instance):
        # Fetch and display nominee details in the GridLayout
        connection = sqlite3.connect("voter_data.db")
        cursor = connection.cursor()
        cursor.execute('SELECT id, name, age, party_name, ward_no, symbol FROM nominees')
        nominee_details = cursor.fetchall()
        connection.close()
        self.nominee_list.clear_widgets()

        # Clear existing widgets in the GridLayout
        # self.ids.nominee_list.clear_widgets()

        # Display the nominee details dynamically by creating buttons
        for nominee in nominee_details:
            nominee_button = Button(
                text=f"{nominee[1]}\nParty: {nominee[3]}\nWard No: {nominee[4]}\nSymbol: {nominee[5]}",
                size_hint=(0.3, 0.1),
                pos_hint={"x": 0.4, "top": 0.7 - 0.2 * (nominee_details.index(nominee) + 1)},
                background_color=(0, 0, 1, 1),
            )
            # Add the nominee data as additional attributes to the button
            nominee_button.nominee_data = {
                'id': nominee[0],
                'name': nominee[1],
                'age': nominee[2],
                'party_name': nominee[3],
                'ward_no': nominee[4],
                'symbol': nominee[5],
            }
            nominee_button.bind(on_release=lambda x, nominee_data=instance.nominee_data: self.show_nominee_options(x, nominee_data))
            self.ids.nominee_list.add_widget(nominee_button)

    def show_nominee_options(self, nominee_data):
        options_popup = Popup(
            title=f"Options for {nominee_data['name']}",
            size_hint=(None, None),
            size=(300, 150)
        )
        options_layout = BoxLayout(orientation='vertical', spacing=10, padding=10)
        edit_button = Button(text="Edit Nominee", on_release=lambda x: self.edit_nominee(nominee_data))
        delete_button = Button(text="Delete Nominee", on_release=lambda x: self.delete_nominee(nominee_data))
        options_layout.add_widget(edit_button)
        options_layout.add_widget(delete_button)
        options_popup.content = options_layout
        options_popup.open()

    def go_back(self):
        self.manager.transition.direction = "right"
        self.manager.current = "signup"

#--------------------------end------------------------------

class EditNomineePopup(FloatLayout):
    nominee_name = ObjectProperty(None)
    age = ObjectProperty(None)
    party_name = ObjectProperty(None)
    ward_no = ObjectProperty(None)
    symbol = ObjectProperty(None)

    def __init__(self, nominee_data, **kwargs):
        super(EditNomineePopup, self).__init__(**kwargs)
        self.nominee_data = nominee_data
        self.set_nominee_data()

    def edit_nominee(self, nominee_data):
        # Update the nominee details in the database
        connection = sqlite3.connect("voter_data.db")
        cursor = connection.cursor()
        cursor.execute('''
            UPDATE nominees
            SET name = ?, age = ?, party_name = ?, ward_no = ?, symbol = ?
            WHERE id = ?
        ''', (self.nominee_name.text, int(self.age.text), self.party_name.text, int(self.ward_no.text),
              self.symbol.text, nominee_data['id']))
        connection.commit()
        connection.close()

        # Close the popup
        self.dismiss()

    def set_nominee_data(self):
        self.nominee_name.text = self.nominee_data['name']
        self.age.text = str(self.nominee_data['age'])
        self.party_name.text = self.nominee_data['party_name']
        self.ward_no.text = str(self.nominee_data['ward_no'])
        self.symbol.text = self.nominee_data['symbol']

class DeleteNomineePopup(FloatLayout):
    def __init__(self, nominee, **kwargs):
        super(DeleteNomineePopup, self).__init__(**kwargs)
        self.nominee = nominee

    def delete_nominee(self):
        # Delete the nominee from the database
        connection = sqlite3.connect("voter_data.db")
        cursor = connection.cursor()
        cursor.execute('DELETE FROM nominees WHERE id = ?', (self.nominee['id'],))
        connection.commit()
        connection.close()

        # Close the popup
        self.dismiss()

# class to display validation result
class logDataWindow(Screen):
    def on_enter(self):
        # Fetch nominee details from the database
        connection = sqlite3.connect("voter_data.db")
        cursor = connection.cursor()
        cursor.execute('SELECT name, party_name, ward_no, symbol FROM nominees')
        nominee_details = cursor.fetchall()
        connection.close()

        # Display the nominee details dynamically by creating buttons
        for nominee in nominee_details:
            nominee_button = Button(
                text=f"{nominee[0]}\nParty: {nominee[1]}\nWard No: {nominee[2]}\nSymbol: {nominee[3]}",
                size_hint=(0.3, 0.1),
                pos_hint={"x": 0.4, "top": 0.7 - 0.2 * (nominee_details.index(nominee) + 1)},
                background_color=(0, 0, 1, 1),
                on_press=self.vote_for_nominee
            )
            self.ids.nominee_layout.add_widget(nominee_button)

    def vote_for_nominee(self, instance):
        nominee_info = instance.text.split('\n')
        nominee_name = nominee_info[0]
        party_name = nominee_info[1].split(":")[1].strip()
        ward_no = int(nominee_info[2].split(":")[1].strip())
        symbol = nominee_info[3].split(":")[1].strip()

           # Increment the vote_count for the selected nominee
        connection = sqlite3.connect("voter_data.db")
        cursor = connection.cursor()
        cursor.execute('''
            UPDATE nominees
            SET vote_count = vote_count + 1
            WHERE name = ? AND party_name = ? AND ward_no = ? AND symbol = ?
        ''', (nominee_name, party_name, ward_no, symbol))
        connection.commit()
        connection.close()
        print(f"Selected Nominee: {nominee_name}, Party: {party_name}, Ward No: {ward_no}, Symbol: {symbol}")

        voted_popup = Popup(title="Voted Successfully",
                            content=Label(text="You have successfully voted for the nominee."),
                            size_hint=(None, None), size=(300, 200))
        voted_popup.open()
        voted_popup.bind(on_dismiss=self.go_to_home)

    def go_to_home(self, instance):
        sm.current = 'home'

# class to display user added result
class useraddedWindow(Screen):
    pass

# class to show final voted result
class finalWindow(Screen):
    def final1(self):
        sm.current = 'home'

# class for managing screens
class windowManager(ScreenManager):
    pass

# kv file
kv = Builder.load_file('bg.kv')
sm = windowManager()

# reading all the data stored
create_database()
users = pd.read_csv('voter_info.csv')
sm.add_widget(homeWindow(name='home'))
sm.add_widget(adminloginWindow(name='login'))
sm.add_widget(signupWindow(name='signup'))
sm.add_widget(logDataWindow(name='logdata'))
sm.add_widget(voterloginWindow(name='voter'))
sm.add_widget(finalWindow(name='final'))
sm.add_widget(useraddedWindow(name='useradded'))
sm.add_widget(addNomineeWindow(name='add_nominee'))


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
