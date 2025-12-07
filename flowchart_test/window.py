from PyQt5.QtWidgets import QApplication, QMainWindow
import sys
from view import FlowChartCanvas

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Flow Chart")
        self.setGeometry(100, 100, 800, 600)

        self.canvas = FlowChartCanvas()
        self.setCentralWidget(self.canvas)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())






#1. Disconnected line
#2. Once ORG > DRT, Turn into red but inverted process didn't work. 
#3. Dragged wrong: once dragged one block, sometimes occurs that all blocks were moved   