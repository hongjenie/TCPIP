from PyQt5.QtWidgets import QApplication, QGraphicsView, QGraphicsScene, QGraphicsRectItem, QGraphicsTextItem
from PyQt5.QtGui import QBrush, QPen, QColor, QFont
from PyQt5.QtCore import Qt, QTimer
import sys

class MyView(QGraphicsView):
    def __init__(self, parent=None):
        super(MyView, self).__init__(parent)
        
        self.scene = QGraphicsScene(self)
        self.scene.setSceneRect(0, 0, 800, 600)
        self.setScene(self.scene)
            
class DraggableLine(QGraphicsRectItem):
    def __init__(self, x, y, width, height):
        super(DraggableLine, self).__init__(x, y, width, height)
        self.setBrush(QBrush(QColor("black")))
        self.setFlag(QGraphicsRectItem.ItemIsMovable, True)
        self.setFlag(QGraphicsRectItem.ItemIsSelectable, True)
        self.start_pos = None

#    def mousePressEvent(self, event):
#        if event.buttons() == Qt.LeftButton:
#            self.start_pos = event.scenePos()
#        super().mousePressEvent(event)
#        
#    def mouseMoveEvent(self, event):
#        if self.start_pos:
#            delta = event.scenePos() - self.start_pos
#            self.moveBy(delta.x(), delta.y())
#            self.start_pos = event.scenePos()
#        super().mouseMoveEvent(event)
#
#    def mouseReleaseEvent(self, event):
#        self.start_pos = None
#        super().mouseReleaseEvent(event)

class FlowchartTestApp(MyView):
    def __init__(self):
        super().__init__()

        self.button1 = QGraphicsRectItem(0, 0, 100, 60)
        self.button1.setBrush(QBrush(QColor("white")))
        self.button1.setPen(QPen(Qt.black))        
        self.button1.setFlag(QGraphicsRectItem.ItemIsMovable, True)
        self.button1.setFlag(QGraphicsRectItem.ItemIsSelectable, True)        

        self.button2 = QGraphicsRectItem(0, 100, 100, 60)
        self.button2.setBrush(QBrush(QColor("white")))
        self.button2.setPen(QPen(Qt.black))        
        self.button2.setFlag(QGraphicsRectItem.ItemIsMovable, True)
        self.button2.setFlag(QGraphicsRectItem.ItemIsSelectable, True)     
        
        self.button3 = QGraphicsRectItem(0, 200, 100, 60)
        self.button3.setBrush(QBrush(QColor("white")))
        self.button3.setPen(QPen(Qt.black))        
        self.button3.setFlag(QGraphicsRectItem.ItemIsMovable, True)
        self.button3.setFlag(QGraphicsRectItem.ItemIsSelectable, True)                
        
        text1 = QGraphicsTextItem("ORG")
        text1.setFont(QFont("Arial", 12))
        text1.setDefaultTextColor(Qt.black)

        text1_rect = text1.boundingRect()
        x = self.button1.rect().x() + (self.button1.rect().width() - text1_rect.width()) / 2
        y = self.button1.rect().y() + (self.button1.rect().height() - text1_rect.height()) / 2
        text1.setPos(x, y)

        text1.setParentItem(self.button1)
        
        text2 = QGraphicsTextItem("DRT")
        text2.setFont(QFont("Arial", 12))
        text2.setDefaultTextColor(Qt.black)

        text2_rect = text2.boundingRect()
        x = self.button2.rect().x() + (self.button2.rect().width() - text2_rect.width()) / 2
        y = self.button2.rect().y() + (self.button2.rect().height() - text2_rect.height()) / 2
        text2.setPos(x, y)

        text2.setParentItem(self.button2)         
        
        text3 = QGraphicsTextItem("ERR")
        text3.setFont(QFont("Arial", 12))
        text3.setDefaultTextColor(Qt.black)

        text3_rect = text3.boundingRect()
        x = self.button3.rect().x() + (self.button3.rect().width() - text3_rect.width()) / 2
        y = self.button3.rect().y() + (self.button3.rect().height() - text3_rect.height()) / 2
        text3.setPos(x, y)

        text3.setParentItem(self.button3)                  
            
        self.scene.addItem(self.button1)
        self.scene.addItem(self.button2)
        self.scene.addItem(self.button3)
        self.line = DraggableLine(400, 30, 450, 5)  # rectangle as a line
        self.scene.addItem(self.line)
        self.line.setPos(150, 30)
    
        self.timer = QTimer()
        self.timer.timeout.connect(self.checkCollision)
        if self.timer.timeout.disconnect:
            self.timer.timeout.connect(self.checknormal)    
        self.timer.start(1)              
    
    def checkCollision(self):
        for button in [self.button1, self.button2, self.button3]:
            if button.collidesWithItem(self.line):
                button.setBrush(QBrush(Qt.red))
                    
    def checknormal(self):
#        if not self.button1.collidesWithItem(self.line):
#            #print("Collision not detected!")
#            self.button1.setBrush(QBrush(Qt.white))  
                           
        for button in [self.button1, self.button2, self.button3]:
            if not button.collidesWithItem(self.line):
                button.setBrush(QBrush(Qt.white))
                   
                                                      
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FlowchartTestApp()
    window.show()
    sys.exit(app.exec())



















