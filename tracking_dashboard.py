"""TrackIR-inspired yaw response editor for WraithRig's tracking tab."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDoubleSpinBox, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QPushButton, QSizePolicy, QSpinBox, QVBoxLayout, QWidget,
)

from yaw_profile import KNOTS, MAX_OFFSET, PRESETS, YawProfile, load_profile, save_profile


class YawChart(QWidget):
    def __init__(self, profile):
        super().__init__()
        self.profile = profile
        self.angle = None
        self.held = False
        self.setMinimumHeight(190)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAccessibleName("Head turn and Free Look response curve")

    def set_input(self, angle, held=False):
        if self.angle != angle or self.held != held:
            self.angle, self.held = angle, held
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#111a24"))
        area = QRectF(55, 21, self.width() - 74, self.height() - 55)
        extent = 60

        def point(angle, output):
            x = area.center().x() + area.width() * angle / (2 * extent)
            y = area.center().y() - area.height() * output / (2 * MAX_OFFSET)
            return QPointF(x, y)

        left = point(-self.profile.dead_zone, MAX_OFFSET)
        right = point(self.profile.dead_zone, -MAX_OFFSET)
        painter.fillRect(QRectF(left, right), QColor("#20342f"))
        for yaw in range(-60, 61, 15):
            painter.setPen(QPen(QColor("#415369" if yaw == 0 else "#293748"), 1))
            painter.drawLine(point(yaw, -MAX_OFFSET), point(yaw, MAX_OFFSET))
            anchor = point(yaw, -MAX_OFFSET)
            painter.setPen(QColor("#a3b3c6"))
            painter.drawText(QRectF(anchor.x() - 19, anchor.y() + 5, 38, 19),
                             Qt.AlignmentFlag.AlignCenter, f"{yaw}°")
        for output in (-24, -12, 0, 12, 24):
            painter.setPen(QPen(QColor("#415369" if output == 0 else "#293748"), 1))
            painter.drawLine(point(-extent, output), point(extent, output))
            anchor = point(-extent, output)
            painter.setPen(QColor("#a3b3c6"))
            painter.drawText(QRectF(4, anchor.y() - 10, 42, 20),
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, str(output))

        line = QPainterPath(point(-extent, self.profile.target(-extent)))
        for yaw in range(-extent + 1, extent + 1):
            line.lineTo(point(yaw, self.profile.target(yaw)))
        painter.setPen(QPen(QColor("#aaf2d1"), 2))
        painter.drawPath(line)

        if self.angle is not None:
            yaw = max(-extent, min(extent, self.angle))
            marker = point(yaw, self.profile.target(self.angle))
            painter.setBrush(QColor("#ffd09c" if self.held else "#ecfff6"))
            painter.setPen(QPen(QColor("#16222d"), 2))
            painter.drawEllipse(marker, 5.5, 5.5)


class TrackingDashboard(QFrame):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.profile, warning = load_profile(path)
        self.applying = False
        self.setObjectName("panel")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 15, 18, 14)
        outer.setSpacing(9)

        self.preset = QComboBox()
        self.preset.addItems((*PRESETS, "Custom"))
        self.preset.setAccessibleName("Response preset")
        self.preset.currentTextChanged.connect(self.select_preset)
        save = QPushButton("Save profile")
        save.clicked.connect(self.save)
        title = QHBoxLayout()
        heading = QLabel("Yaw response")
        heading.setObjectName("section")
        title.addWidget(heading)
        title.addStretch()
        title.addWidget(self.preset)
        title.addWidget(save)
        outer.addLayout(title)

        self.notice = QLabel(warning)
        self.notice.setObjectName("quiet")
        self.notice.setWordWrap(True)
        self.notice.setVisible(bool(warning))
        outer.addWidget(self.notice)
        caption = QLabel("Forza Free Look · mouse counts vs. head turn from center")
        caption.setObjectName("quiet")
        outer.addWidget(caption)
        self.chart = YawChart(self.profile)
        outer.addWidget(self.chart, 1)

        self.speed = QDoubleSpinBox()
        self.speed.setRange(0.25, 3.0)
        self.speed.setSingleStep(0.1)
        self.speed.setSuffix("×")
        self.speed.setToolTip("Scale how much the view turns for the same head movement.")
        self.dead_zone = QDoubleSpinBox()
        self.dead_zone.setRange(0, 12)
        self.dead_zone.setDecimals(1)
        self.dead_zone.setSingleStep(0.5)
        self.dead_zone.setSuffix("°")
        self.dead_zone.setToolTip("Ignore small head turns near the center.")
        self.smoothing = QSpinBox()
        self.smoothing.setRange(0, 250)
        self.smoothing.setSingleStep(10)
        self.smoothing.setSuffix(" ms")
        self.smoothing.setToolTip("Larger values soften quick changes and increase response delay.")
        self.invert = QCheckBox("Invert yaw")
        self.center = QPushButton("Center preview")
        self.center.setEnabled(False)
        controls = QGridLayout()
        controls.setHorizontalSpacing(10)
        controls.setVerticalSpacing(4)
        for col, (name, box) in enumerate((
            ("Speed", self.speed), ("Dead zone", self.dead_zone), ("Smoothing", self.smoothing)
        )):
            caption = QLabel(name)
            caption.setBuddy(box)
            controls.addWidget(caption, 0, col)
            controls.addWidget(box, 1, col)
            box.valueChanged.connect(lambda _value: self.read_controls())
        controls.addWidget(self.invert, 1, 3)
        controls.addWidget(self.center, 1, 4)
        self.invert.toggled.connect(lambda _value: self.read_controls())
        outer.addLayout(controls)

        points = QGridLayout()
        points.setHorizontalSpacing(10)
        points.setVerticalSpacing(4)
        point_label = QLabel("Curve points")
        hint = QLabel("After dead zone")
        hint.setObjectName("quiet")
        points.addWidget(point_label, 0, 0)
        points.addWidget(hint, 1, 0)
        self.points = []
        for index, angle in enumerate(KNOTS[1:]):
            box = QSpinBox()
            box.setRange(0, MAX_OFFSET)
            label = QLabel(f"{angle}°")
            label.setBuddy(box)
            box.setAccessibleName(f"Mouse counts at {angle} degrees past dead zone")
            points.addWidget(label, 0, index + 1)
            points.addWidget(box, 1, index + 1)
            box.valueChanged.connect(lambda _value, idx=index: self.read_controls(idx))
            self.points.append(box)
        outer.addLayout(points)
        self.apply_profile(self.profile)

    def select_preset(self, name):
        if not self.applying and name in PRESETS:
            self.apply_profile(PRESETS[name])
            self.notice.setText("Profile ready for the next F8 start.")
            self.notice.show()

    def apply_profile(self, profile):
        self.applying = True
        self.profile = profile
        self.speed.setValue(profile.speed)
        self.dead_zone.setValue(profile.dead_zone)
        self.smoothing.setValue(profile.smoothing_ms)
        self.invert.setChecked(profile.invert)
        for box, output in zip(self.points, profile.points):
            box.setValue(output)
        name = next((name for name, preset in PRESETS.items() if preset == profile), "Custom")
        self.preset.setCurrentText(name)
        self.chart.profile = profile
        self.chart.update()
        self.applying = False

    def read_controls(self, changed_point=None):
        if self.applying:
            return
        points = [box.value() for box in self.points]
        if changed_point is not None:
            value = points[changed_point]
            points[:changed_point] = [min(x, value) for x in points[:changed_point]]
            points[changed_point + 1:] = [max(x, value) for x in points[changed_point + 1:]]
        self.apply_profile(YawProfile(
            self.speed.value(), self.dead_zone.value(), self.smoothing.value(),
            self.invert.isChecked(), tuple(points),
        ))
        self.notice.setText("Profile ready for the next F8 start.")
        self.notice.show()

    def save(self):
        try:
            save_profile(self.path, self.profile)
        except (OSError, ValueError):
            self.notice.setText("Could not save profile. Current settings are still active.")
        else:
            self.notice.setText("Profile saved.")
        self.notice.show()
