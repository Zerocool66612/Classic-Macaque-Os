"""Sound control panel, using Macaque's asynchronous hardware task runner."""
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QCheckBox, QComboBox, QHBoxLayout, QLabel, QPushButton, QSlider
from reliability_panels import Panel

class Sound(Panel):
    app_name = 'Sound'

    def __init__(self, d):
        super().__init__(d)
        self.devices = []
        self.active = QLabel()
        self.active.setTextFormat(Qt.PlainText)
        self.active.setWordWrap(True)
        self.v.addWidget(self.active)
        self.v.addWidget(QLabel('Output device'))
        self.output = QComboBox()
        self.output.setAccessibleName('Output device')
        self.output.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.output.setMinimumContentsLength(20)
        self.v.addWidget(self.output)
        self.move_audio = QCheckBox('Move currently playing audio')
        self.move_audio.setChecked(True)
        self.v.addWidget(self.move_audio)
        self.use_output = self.button('Use selected output', self.select_output)
        self.v.addWidget(QLabel('Output volume'))
        row = QHBoxLayout()
        self.v.addLayout(row)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 100)
        self.slider.setAccessibleName('Output volume')
        self.value = QLabel('—')
        row.addWidget(self.slider, 1)
        row.addWidget(self.value)
        self.slider.valueChanged.connect(lambda value: self.value.setText(f'{value}%'))
        row = QHBoxLayout()
        self.v.addLayout(row)
        self.volume_button = QPushButton('Apply volume')
        self.volume_button.clicked.connect(self.apply_volume)
        row.addWidget(self.volume_button)
        self.mute_button = QPushButton('Mute')
        self.mute_button.clicked.connect(lambda: self.change('mute'))
        row.addWidget(self.mute_button)
        self.test_button = QPushButton('Test sound')
        self.test_button.clicked.connect(lambda: self.change('test'))
        row.addWidget(self.test_button)
        self.button('Refresh devices', self.refresh)
        self.button('Microphone & audio devices…', lambda: d.launch('Audio Devices'))
        self.button('Classic Sounds…', lambda: d.launch('Classic Sounds'))
        self.v.addStretch()
        self.output.currentIndexChanged.connect(self.selected)
        self.selected()
        self.refresh()

    def request_audio(self, payload):
        self.request(payload, self.loaded, helper='audio_output_backend.py', timeout=45000)

    def refresh(self):
        self.request_audio({'action': 'status'})

    def loaded(self, data):
        self.devices = data['outputs']
        default = data['default_output']
        self.output.blockSignals(True)
        self.output.clear()
        for item in self.devices:
            label = item['description'] + (' (muted)' if item['muted'] else '')
            self.output.addItem(label, item['name'])
            self.output.setItemData(self.output.count()-1, label, Qt.ToolTipRole)
        index = self.output.findData(data.get('selected_output', default))
        self.output.setCurrentIndex(index if index >= 0 else (0 if self.devices else -1))
        self.output.blockSignals(False)
        active = next((x['description'] for x in self.devices if x['name'] == default), None)
        self.active.setText('Current output: '+active if active else 'No default output selected.')
        self.selected()
        if data.get('operation') in ('select', 'volume') and data.get('selected_output') == default:
            device = next((x for x in self.devices if x['name'] == default), None)
            if device:
                QSettings('MacaqueOS','ClassicControlStripDesktop').setValue('savedSystemVolume', device['percent'])

    def selected(self, *_):
        device = next((x for x in self.devices if x['name'] == self.output.currentData()), None)
        for widget in (self.output, self.move_audio, self.use_output, self.slider,
                       self.volume_button, self.mute_button, self.test_button):
            widget.setEnabled(device is not None)
        if device:
            self.slider.setValue(device['percent'])
            self.value.setText(f"{device['percent']}%")
            self.mute_button.setText('Unmute' if device['muted'] else 'Mute')
        else:
            self.value.setText('—')

    def change(self, op, **kwargs):
        if self.output.currentData():
            self.request_audio(dict(action=op, name=self.output.currentData(), **kwargs))

    def select_output(self):
        self.change('select', move=self.move_audio.isChecked())

    def apply_volume(self):
        self.change('volume', percent=self.slider.value())
