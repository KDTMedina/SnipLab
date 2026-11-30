"""Full-screen overlay for drag-selecting a capture region.

Look and feel (modelled on the PowerToys-style snipping overlays):
  * idle:    dashed guide lines through the pointer, a small coordinate badge,
             and a round magnifier with a crosshair, offset from the pointer
  * dragging: green tinted selection, width / height brackets with badges,
             a big "W x H" label, and the magnifier following the pointer
"""
from __future__ import annotations

from PySide6.QtCore import QPoint, QPointF, QRect, QRectF, Qt, Signal
from PySide6.QtGui import (QColor, QCursor, QFont, QPainter, QPainterPath, QPen, QPixmap)
from PySide6.QtWidgets import QWidget

LOUPE_RADIUS = 84      # logical pixels
LOUPE_OFFSET = 100     # distance of the magnifier centre from the pointer
LOUPE_ZOOM = 3
TEAL = QColor("#26c6a5")
GUIDE = QColor(80, 200, 170, 210)
BADGE_BG = QColor(140, 200, 140)
BADGE_FG = QColor("#1b2e1f")
SELECTION_FILL = QColor(20, 140, 90, 90)


class RegionOverlay(QWidget):
    selected = Signal(QPixmap)
    cancelled = Signal()

    def __init__(self, screen, pixmap: QPixmap):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setScreen(screen)
        self.setGeometry(screen.geometry())
        self.setCursor(Qt.BlankCursor)          # the guide lines mark the pointer instead
        self.setMouseTracking(True)
        self._pix = pixmap
        self._origin: QPoint | None = None
        self._sel = QRect()
        self._pos = self.mapFromGlobal(QCursor.pos())

    @property
    def _dpr(self) -> float:
        return self._pix.devicePixelRatio()

    # --- painting -----------------------------------------------------
    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.drawPixmap(self.rect(), self._pix)
        if self._sel.isNull():
            self._paint_guides(p)
        else:
            self._paint_selection(p)
        self._paint_loupe(p)

    def _badge(self, p: QPainter, text: str, center: QPointF, point_size: int = 9):
        font = QFont("Segoe UI", point_size)
        font.setBold(True)
        p.setFont(font)
        fm = p.fontMetrics()
        w, h = fm.horizontalAdvance(text) + 12, fm.height() + 4
        r = QRectF(center.x() - w / 2, center.y() - h / 2, w, h)
        r.moveLeft(max(2.0, min(r.left(), self.width() - w - 2)))      # keep on screen
        r.moveTop(max(2.0, min(r.top(), self.height() - h - 2)))
        p.setPen(Qt.NoPen)
        p.setBrush(BADGE_BG)
        p.drawRoundedRect(r, 3, 3)
        p.setPen(BADGE_FG)
        p.drawText(r, Qt.AlignCenter, text)

    def _paint_guides(self, p: QPainter):
        pen = QPen(GUIDE, 1, Qt.DashLine)
        pen.setCosmetic(True)
        p.setPen(pen)
        x, y = self._pos.x(), self._pos.y()
        p.drawLine(x, 0, x, self.height())
        p.drawLine(0, y, self.width(), y)
        label = f"{int(x * self._dpr)} x {int(y * self._dpr)}"
        self._badge(p, label, QPointF(x + 42, y + 14))

    def _paint_selection(self, p: QPainter):
        r = self._sel
        w, h = int(r.width() * self._dpr), int(r.height() * self._dpr)
        p.fillRect(r, SELECTION_FILL)
        p.setPen(QPen(TEAL, 1))
        p.setBrush(Qt.NoBrush)
        p.drawRect(r)

        # width bracket above the selection (inside it when there is no room)
        y = r.top() - 10
        if y < 14:
            y = r.top() + 10
        p.setPen(QPen(TEAL, 1))
        p.drawLine(r.left(), y, r.right(), y)
        p.drawLine(r.left(), y - 4, r.left(), y + 4)
        p.drawLine(r.right(), y - 4, r.right(), y + 4)
        self._badge(p, str(w), QPointF(r.center().x(), y))

        # height bracket to the left of the selection
        x = r.left() - 10
        if x < 24:
            x = r.left() + 10
        p.setPen(QPen(TEAL, 1))
        p.drawLine(x, r.top(), x, r.bottom())
        p.drawLine(x - 4, r.top(), x + 4, r.top())
        p.drawLine(x - 4, r.bottom(), x + 4, r.bottom())
        self._badge(p, str(h), QPointF(x, r.center().y()))

        # big size label
        font = QFont("Segoe UI", 20)
        font.setBold(True)
        p.setFont(font)
        p.setPen(TEAL)
        p.drawText(QRectF(r), Qt.AlignCenter, f"{w} x {h}")

    def _paint_loupe(self, p: QPainter):
        pos = QPointF(self._pos)
        r = LOUPE_RADIUS
        ox = LOUPE_OFFSET if pos.x() + LOUPE_OFFSET + r < self.width() else -LOUPE_OFFSET
        oy = LOUPE_OFFSET if pos.y() + LOUPE_OFFSET + r < self.height() else -LOUPE_OFFSET
        c = pos + QPointF(ox, oy)

        circle = QPainterPath()
        circle.addEllipse(c, r, r)
        p.save()
        p.setClipPath(circle)
        p.fillPath(circle, QColor(30, 30, 30))
        half = r / LOUPE_ZOOM * self._dpr                     # magnified area, in device pixels
        source = QRectF(pos.x() * self._dpr - half, pos.y() * self._dpr - half, 2 * half, 2 * half)
        p.drawPixmap(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r), self._pix, source)
        p.restore()

        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(Qt.black, 4))
        p.drawEllipse(c, r, r)
        p.setPen(QPen(Qt.white, 2))
        p.drawEllipse(c, r, r)

        gap, arm, t = 14.0, r - 14.0, 6.0                     # crosshair: four bars around the centre
        bars = [QRectF(c.x() - t / 2, c.y() - arm, t, arm - gap),
                QRectF(c.x() - t / 2, c.y() + gap, t, arm - gap),
                QRectF(c.x() - arm, c.y() - t / 2, arm - gap, t),
                QRectF(c.x() + gap, c.y() - t / 2, arm - gap, t)]
        p.setPen(QPen(Qt.black, 1))
        p.setBrush(Qt.white)
        for bar in bars:
            p.drawRect(bar)

    # --- mouse / keys -------------------------------------------------
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._origin = e.position().toPoint()
            self._sel = QRect(self._origin, self._origin)
            self.update()
        elif e.button() == Qt.RightButton:
            self._cancel()

    def mouseMoveEvent(self, e):
        self._pos = e.position().toPoint()
        if self._origin is not None:
            self._sel = QRect(self._origin, self._pos).normalized()
        self.update()

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.LeftButton or self._origin is None:
            return
        sel = QRect(self._origin, e.position().toPoint()).normalized()
        self._origin = None
        if sel.width() < 4 or sel.height() < 4:
            self._sel = QRect()
            self.update()
            return
        dpr = self._dpr
        device_rect = QRect(round(sel.x() * dpr), round(sel.y() * dpr),
                            round(sel.width() * dpr), round(sel.height() * dpr))
        crop = self._pix.copy(device_rect)
        crop.setDevicePixelRatio(1.0)
        self.selected.emit(crop)
        self.close()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self._cancel()

    def _cancel(self):
        self.cancelled.emit()
        self.close()