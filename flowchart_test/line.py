from PyQt5.QtWidgets import QGraphicsLineItem
from PyQt5.QtGui import QPen
from PyQt5.QtCore import Qt

class ConnectionLine(QGraphicsLineItem):
    def __init__(self, start_pos, end_pos):
        super().__init__()
        self.setPen(QPen(Qt.black, 5))
        self.update_position(start_pos, end_pos)

    def update_position(self, start_pos, end_pos):
        self.setLine(start_pos.x(), start_pos.y(), end_pos.x(), end_pos.y())

    def maintain_position(self, start_pos, end_pos):
        self.setLine()



