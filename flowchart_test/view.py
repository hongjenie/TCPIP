from PyQt5.QtWidgets import QGraphicsView, QGraphicsScene
from PyQt5.QtGui import QBrush
from PyQt5.QtCore import Qt
from node import BlockItem
from line import ConnectionLine

class FlowChartCanvas(QGraphicsView):
    def __init__(self):
        super().__init__()
        self.scene = QGraphicsScene()
        self.setScene(self.scene)
        self.blocks = []
        self.temp_line = None
        self.drawing_line = False
        self.start_block = None
        #self.connect_sucessed_flag = False

        self.init_blocks()

    def init_blocks(self):
        b1 = BlockItem(50, 50, label="DRT")
        b2 = BlockItem(300, 50, label="ORG")

        self.scene.addItem(b1)
        self.scene.addItem(b2)

        self.blocks.extend([b1, b2])

    def mousePressEvent(self, event):
        pos = self.mapToScene(event.pos())

        # 시작 포트를 클릭하면 선 그리기 시작
        for block in self.blocks:
            if (block.get_output_port() - pos).manhattanLength() < 10:
                self.drawing_line = True
                self.start_block = block
                self.temp_line = ConnectionLine(block.get_output_port(), pos)
                self.scene.addItem(self.temp_line)
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.drawing_line and self.temp_line:
            pos = self.mapToScene(event.pos())
            self.temp_line.update_position(self.start_block.get_output_port(), pos)
        else:
            super().mouseMoveEvent(event)

    def disconnect(self):
        if self.connected_line:
            scene = self.scene()
            if scene:
                scene.removeItem(self.connected_line)
            self.connected_line = None
            self.setBrush(QBrush(Qt.white))

    def mouseReleaseEvent(self, event):
        if self.drawing_line:
            pos = self.mapToScene(event.pos())
    
            target_block = None
    
            # 1. 입력 포트에 마우스를 뗐는지 확인
            for block in self.blocks:
                if block is not self.start_block:
                    if (block.get_input_port() - pos).manhattanLength() < 15:
                        target_block = block
                        break
                    
            # 2. 연결 성공
            if target_block:
                if target_block.connected_line:
                    target_block.disconnect()                        

                else:    
                    self.temp_line.update_position(
                    self.start_block.get_output_port(),
                    target_block.get_input_port()
                )
                    target_block.setConnected(True)
                    #self.setConnected(True)

            # 3. 연결 실패
            else:
                self.scene.removeItem(self.temp_line)
                #self.setConnected(False)
                #print("연결 실패")
    
            # 4. 상태 초기화
            self.drawing_line = False
            self.temp_line = None
            self.start_block = None
    
        else:
            super().mouseReleaseEvent(event)
    


