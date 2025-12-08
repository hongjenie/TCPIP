from PyQt5.QtWidgets import QGraphicsRectItem, QGraphicsTextItem
from PyQt5.QtGui import QBrush, QPen
from PyQt5.QtCore import Qt

class BlockItem(QGraphicsRectItem):
    def __init__(self, x, y, width=100, height=50, label="Block"):
        super().__init__(x, y, width, height)
        self.setBrush(QBrush(Qt.white))
        self.setPen(QPen(Qt.black, 2))
        self.setFlags(self.ItemIsMovable | self.ItemIsSelectable)

        self.text = QGraphicsTextItem(label, self)
        self.text.setDefaultTextColor(Qt.black)
        self.text.setPos(x + 10, y + 10)

        self.input_port = (x, y + height // 2)
        self.output_port = (x + width, y + height // 2)

        self.connected_line = None

    def get_input_port(self):
        rect = self.rect()
        return self.mapToScene(rect.left(), rect.center().y())

    def get_output_port(self):
        rect = self.rect()
        return self.mapToScene(rect.right(), rect.center().y())

    def setConnected(self, line):
        self.connected_line = line
        if line is None:
            self.setBrush(QBrush(Qt.white))
        else:
            self.setBrush(QBrush(Qt.red))

    def disconnect(self):
        if self.connected_line:
            scene = self.scene()
            if scene:
                scene.removeItem(self.connected_line)
            self.connected_line = True
            self.setBrush(QBrush(Qt.white))
