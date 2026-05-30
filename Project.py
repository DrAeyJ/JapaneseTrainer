import random
import sqlite3
import sys
import io

from PyQt5 import uic, QtGui
from PyQt5.QtWidgets import QApplication, QMainWindow, QInputDialog, QMessageBox, QLineEdit, QPlainTextEdit, QDialog, QSpacerItem, QSizePolicy


class CustomInputDialog(QInputDialog):

    def __init__(self, font, parent=None):
        super().__init__(parent)
        self.custom_font = font

    def showEvent(self, event):
        super().showEvent(event)
        self.setFont(self.custom_font); self.setStyleSheet("QLineEdit { font-size: 18pt; }")
        for child in self.findChildren((QLineEdit, QPlainTextEdit)): child.setFont(self.custom_font)


class JapaneseTrainer(QMainWindow):

    def __init__(self):
        from template_file import template

        super().__init__()
        f = io.StringIO(template)
        uic.loadUi(f, self)

        self.mFont = QtGui.QFont(); self.mFont.setPointSize(18); self.mFont.setFamily('Calibri')

        self.hiragana_btn.clicked.connect(self.run_test_h)
        self.katakana_btn.clicked.connect(self.run_test_k)
        self.cards_btn.clicked.connect(self.run_card)
        self.alphabet_btn.clicked.connect(self.alphabet_show)
    
    def run_test_h(self): self.run_test('hiragana')
    def run_test_k(self): self.run_test('katakana')
    
    def run_test(self, alphabet):
        from msg_file import msg

        answers = []; answersright = []; used_letters = []; right_answers = []; your_answers = []

        for _ in range(10):
            x, y, used, right_answer, your_answer = self.call_answer(alphabet, used_letters, self.mFont)
            used_letters.append(used)
            answers.append(x)
            answersright.append(y)
            right_answers.append(right_answer)
            your_answers.append(your_answer)
        totalscore = sum(answersright)

        message = QMessageBox(); message.setFont(self.mFont); message.setWindowTitle("Your results"); message.setText(f"{random.choice(msg[totalscore])}      ")
        message.exec_()
        text = '<br>'.join([f'{used_letters[i]} - {right_answers[i]} ({your_answers[i]})' for i in range(10)])
        message = QMessageBox(); message.setFont(self.mFont); message.setWindowTitle("Compare your answers"); message.setText(text)
        message.exec_()

    def call_answer(self, alphabet, used_letters, font, repeat=False):
        con = sqlite3.connect("japanese.sqlite")
        cur = con.cursor()
        
        result = str(random.choice(cur.execute(f"""select symbol from japanese where alphabet like '{alphabet}'""").fetchall()))[2]
        if result in used_letters:
            return self.call_answer(alphabet, used_letters, font, repeat)

        indialog = CustomInputDialog(font, self); indialog.setWindowTitle('Tester')
        if not repeat:
            indialog.setLabelText(f'Write the transcription: {result}  ')
        else:
            indialog.setLabelText(f'Invalid value, try again: {result}  ')
        ok = indialog.exec_() == QDialog.Accepted
        answer = (indialog.textValue(), ok)   

        if answer[0] not in str(cur.execute(f"""select transcription from japanese where alphabet like '{alphabet}'""").fetchall()):
            return self.call_answer(alphabet, used_letters, font, repeat=True)
        else:
            con.close()
            if self.check_result(result, answer)[0]:
                return answer[0], 1, result, self.check_result(result, answer)[1], answer[0]
            else:
                return answer[0], 0, result, self.check_result(result, answer)[1], answer[0]

    @staticmethod
    def check_result(res, answ):
        con = sqlite3.connect("japanese.sqlite")
        cur = con.cursor()
        x = str(cur.execute(f"""select transcription from japanese where symbol like '{res}'""").fetchall()).split("'")[1]
        con.close()
        if str(answ[0]) == str(x):
            return True, str(x)
        else:
            return False, str(x)

    def run_card(self):
        con = sqlite3.connect("japanese.sqlite")
        cur = con.cursor()
        syllable = str(random.choice(cur.execute(f"""select symbol 
                                                 from japanese""").fetchall()))[2]
        msg = QMessageBox()
        msg.setWindowTitle("Flashcard")
        syllalph = str((cur.execute(f"""select alphabet 
                                    from japanese 
                                    where symbol like '{syllable}'""").fetchall()))[3:11]
        sylltranscription = str(cur.execute(f"""select transcription 
                                            from japanese 
                                            where symbol like '{syllable}'""").fetchall()).split("'")[1]
        msg.setText(f"               {syllable} - {sylltranscription} \n ({syllalph} alphabet)     ")
        msg.setFont(self.mFont)
        msg.exec_()

    def alphabet_show(self):
        from alphabet_btn_text import text_h_k

        message = QMessageBox(self)
        message.setWindowTitle("Japanese Alphabets")
        message.setText(text_h_k)
        
        hspacer = QSpacerItem(500, 0, QSizePolicy.Minimum, QSizePolicy.Expanding)
        layout = message.layout()
        # noinspection PyArgumentList
        layout.addItem(hspacer, layout.rowCount(), 0, 1, layout.columnCount())
        
        message.setStyleSheet("QLabel { font-size: 14pt; white-space: pre-wrap; }")
        message.exec_()


app = QApplication(sys.argv)
ex = JapaneseTrainer()
ex.show()
sys.exit(app.exec())