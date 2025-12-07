from PyQt5.QtWidgets import QGraphicsRectItem, QGraphicsTextItem
from PyQt5.QtGui import QBrush, QPen
from PyQt5.QtCore import Qt
#from view import FlowChartCanvas

class BlockItem(QGraphicsRectItem):
    def __init__(self, x, y, width=80, height=50, label="Block"):
        super().__init__(x, y, width, height)
        self.setBrush(QBrush(Qt.white))
        self.setPen(QPen(Qt.black, 2))
        self.setFlags(self.ItemIsMovable | self.ItemIsSelectable)
        self.connected= False

        # Label
        self.text = QGraphicsTextItem(label, self)
        self.text.setDefaultTextColor(Qt.black)
        self.text.setPos(x + 20, y + 15)

        # Port positions (for connections)
        self.input_port = (x, y + height // 2)
        self.output_port = (x + width, y + height // 2)

    def get_input_port(self):
        rect = self.rect()
        return self.mapToScene(rect.left(), rect.center().y())

    def get_output_port(self):
        rect = self.rect()
        return self.mapToScene(rect.right(), rect.center().y())

    def setConnected(self, flag):
        self.connected = flag
        if flag:
            self.setBrush(QBrush(Qt.red))
        else:
            self.setBrush(QBrush(Qt.white))    