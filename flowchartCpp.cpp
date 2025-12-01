#include <QApplication>
#include <QGraphicsScene>
#include <QGraphicsView>
#include <QGraphicsRectItem>

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);

    QGraphicsScene scene;
    QGraphicsView view(&scene);

    // (x, y, width, height)
    QGraphicsRectItem* node = scene.addRect(0, 0, 100, 50);
    node->setFlag(QGraphicsItem::ItemIsMovable, true);     // 마우스로 이동 가능
    node->setFlag(QGraphicsItem::ItemIsSelectable, true);  // (선택 가능: 선택 테두리 표시용)

    view.setRenderHint(QPainter::Antialiasing, true);
    view.setWindowTitle("Qt C++ Movable Node (QGraphicsView)");
    view.resize(640, 480);
    view.show();

    return app.exec();
}
