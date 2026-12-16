"""Reference texts written after the C source, for make_refpages.py (audit 2026-12-13, asked for by the user).

90 of 118 pages had a text that said nothing: the object's name as its description, "The X message, with arguments", or
a general text that was wrong for the object ("bang: outputs the current value"). No source of Jamoma describes these
entries, so each text here was written after reading what the code does. Entries of the .maxref.yml files keep theirs.

CLASSES: texts by class of the DSP/AudioGraph library; an object that wraps the class gets them.
OBJECTS: texts by object; they win over every other source.
Keys: 'brief' (one line), 'desc' (text), 'messages' and 'attributes' {name: text}, 'in' and 'out' [text per port].
"""

# Every wrapped class has these.
COMMON_ATTRIBUTES = {
    'bypass': 'When on (1), the signal passes through unprocessed',
    'mute': 'When on (1), the output is silent',
    'sampleRate': 'Sample rate in Hz the object calculates with; Max sets it when audio is turned on',
    'numChannels': 'Number of audio channels the object puts out',
}
COMMON_MESSAGES = {
    'getProcessingBenchmark': 'Report the average processing time from the dumpout outlet (only in builds made with '
                              'benchmarking; for developers)',
    'resetBenchmarking': 'Start the time measurement of getProcessingBenchmark again (for developers)',
    'test': "Run the class's built-in unit test and write the result to the console (for developers)",
    'calculate': 'Process the numbers that follow as if they were samples and send the result to the dumpout outlet',
}
CLEAR = 'Set the memory of the filter to zero (stops clicks and ringing, e.g. after a bad value)'

CLASSES = {
    'adsr': {
        'desc': 'Generates an envelope with attack, decay, sustain and release. trigger 1 starts it, trigger 0 starts '
                'the release; the input signal can trigger it, too: above 0.5 is on.',
        'messages': {'dictionary': 'Take a note from a Jamoma Graph (#) object: a velocity above 0 triggers the envelope, '
                                   'velocity 0 releases it; not for the user'},
        'attributes': {'attack': 'Attack time in milliseconds', 'decay': 'Decay time in milliseconds',
                       'release': 'Release time in milliseconds', 'sustain': 'Sustain level in decibels',
                       'linearSustain': 'Sustain level as a linear amplitude (0.5 = -6 dB)',
                       'trigger': '1 starts the envelope, 0 starts the release',
                       'mode': 'Curve of the envelope: linear, exponential, or hybrid (linear attack, exponential '
                               'decay and release)'}},
    'allpass': {
        'desc': 'An allpass filter passes all frequencies equally loud and changes their phase. The structure is chosen '
                'with the filter attribute, its coefficients are set directly.',
        'messages': {'clear': CLEAR, 'getFilters': 'Output the names of the filter structures from the dumpout outlet',
                     'setCoefficients': 'Set the coefficients: one number for the structures allpass.1a, 1b and 1c, two '
                                        'for allpass.2a and 2b'},
        'attributes': {'filter': 'Filter structure: allpass.1a, 1b, 1c (first order) or allpass.2a, 2b (second order)'}},
    'array': {
        'desc': 'Holds one instance of any Jamoma DSP class for each channel, so each channel can have its own settings. '
                'Without @class it is a gain stage.',
        'messages': {'set': 'Set an attribute of the instances: "set frequency 500" for all, "set 2 frequency 500" for one '
                            '(counted from 0)'},
        'attributes': {'class': 'DSP class of the instances, e.g. gain, filter, delay',
                       'size': 'Number of instances; follows the number of channels, so it is not set by hand'}},
    'audio.join': {
        'desc': 'Joins the multichannel signals of its inlets into one signal, one after the other. If only the first '
                'inlet is connected, its channels are doubled. The argument sets the number of inlets.'},
    'audio.offset': {
        'desc': 'Moves the channels of a multichannel signal: a positive offset puts silent channels before them, a '
                'negative one removes channels from the start.',
        'attributes': {'offset': 'Number of silent channels added in front (positive) or channels removed (negative)'}},
    'audio.pick': {
        'desc': 'Puts out only the channels listed in picks, in that order. A channel may appear twice; a number above '
                'the number of incoming channels gives silence.',
        'attributes': {'picks': 'List of channels to put out, counted from 1, e.g. 1 3 5'}},
    'audio.sig': {
        'desc': 'Turns a number into a constant multichannel signal, like sig~ for Jamoma AudioGraph.',
        'messages': {'dictionary': 'Take the value from a Jamoma Graph (#) object; not for the user'},
        'attributes': {'value': 'Value of every sample of the signal'}},
    'audio.split': {
        'desc': 'Splits a multichannel signal into several signals with fewer channels. The argument sets the number of '
                'outlets, groups sets how many channels each one gets.',
        'attributes': {'groups': 'Number of channels for each outlet, e.g. 2 1 2'}},
    'average': {
        'desc': 'Puts out the average of the last samples: of the samples themselves, of their absolute values or as '
                'RMS (a measure of loudness).',
        'messages': {'clear': 'Forget all samples received so far and start the average at 0'},
        'attributes': {'interval': 'Number of samples the average is taken over (1 to maxInterval)',
                       'maxInterval': 'Largest possible interval in samples; changing it reserves new memory',
                       'mode': 'bipolar (average of the samples), absolute (of their absolute values) or rms (root '
                               'mean square)'}},
    'clipper': {
        'desc': 'Limits each sample to the range between lowBound and highBound (hard clipping).',
        'attributes': {'lowBound': 'Lowest sample value that passes', 'highBound': 'Highest sample value that passes'}},
    'count': {
        'desc': 'Puts out the number of samples counted since the start or the last reset; made to check that an audio '
                'graph is processed once per vector.',
        'messages': {'reset': 'Start counting at 0 again'}},
    'dcblock': {
        'desc': 'Removes a constant offset (DC) from a signal, which makes no sound but wastes level and clicks.',
        'messages': {'clear': CLEAR}},
    'degrade': {
        'desc': 'Makes audio sound like an early digital device: fewer bits and a lower sample rate.',
        'attributes': {'bitdepth': 'Number of bits per sample, 1 to 24; fewer bits give more noise',
                       'srRatio': 'Sample rate of the result as a part of the real one: 1 = unchanged, 0.5 = half, and '
                                  'so on'}},
    'delay': {
        'desc': 'Delays a signal. The longest delay is the argument, in samples, or set with delayMax.',
        'messages': {'clear': 'Empty the delay memory: what is still in it is not heard'},
        'attributes': {'delay': 'Delay time in milliseconds', 'delayInSamples': 'Delay time in samples',
                       'delayMax': 'Longest possible delay in milliseconds; changing it reserves new memory',
                       'delayMaxInSamples': 'Longest possible delay in samples; changing it reserves new memory',
                       'interpolation': 'How values between two samples are found: none, linear, cosine or cubic (best)'}},
    'fft': {
        'desc': 'Converts each signal vector into its spectrum (or back, with inverse). The signal vector size of Max is '
                'the size of the transform.',
        'attributes': {'inverse': 'When on (1), converts a spectrum back into a signal',
                       'mode': 'real (one channel of audio) or complex (pairs of real and imaginary channels)',
                       'algorithm': 'Program library for the transform: ooura'}},
    'filter': {
        'desc': 'One object for all filters of Jamoma DSP; type chooses the filter.',
        'messages': {'clear': CLEAR,
                     'getTypes': 'Output the names of all filter types from the dumpout outlet',
                     'mode': 'Set the mode of a filter type that has several (e.g. lowpass, highpass or bandpass of svf)'},
        'attributes': {'frequency': 'Cutoff or center frequency in Hz',
                       'q': 'Resonance: how narrow or how strong the filter is around its frequency; not every type '
                            'uses it',
                       'type': 'Filter type, e.g. lowpass.butterworth.2; getTypes lists them. Changed in 0.5.7 for Max 9: '
                               'lowpass.butterworth.1 was much too loud (23 dB at 1000 Hz, more at lower frequencies) and now has '
                               'the level of the other filters. svf gave no usable sound before and works now; its q goes up to 10, '
                               'higher values act like 10'}},
    'function': {
        'desc': 'Sends each sample through a function of the Jamoma FunctionLib (input and output 0 to 1), e.g. to shape '
                'a control signal.',
        'messages': {'getFunctions': 'Output the names of all functions from the dumpout outlet'},
        'attributes': {'function': 'Name of the function, e.g. linear, power, cosine',
                       'mode': 'generate (calculate each sample), lookup (read it from a table: faster) or apply '
                               '(multiply the signal vector with the function, as a window)',
                       'numPoints': 'Size of the table for the modes lookup and apply',
                       'padding': 'Number of zeros at each end of the vector in the mode apply'}},
    'gain': {
        'desc': 'Sets the level of a signal. The same gain can be given in decibels, as an amplitude or as a MIDI value.',
        'attributes': {'gain': 'Gain in decibels (0 = unchanged)', 'linearGain': 'Gain as an amplitude (1 = unchanged)',
                       'midiGain': 'Gain on the scale of a Max gain~ fader (100 = 0 dB)',
                       'interpolated': 'When on (1), a new gain is reached smoothly over one signal vector, without clicks'}},
    'highmidlowshelf': {
        'desc': 'Sets the gain of three frequency bands (low, middle, high) with one filter per channel.',
        'messages': {'clear': CLEAR},
        'attributes': {'frequencyLm': 'Frequency in Hz between the low and the middle band; must be below frequencyMh',
                       'frequencyMh': 'Frequency in Hz between the middle and the high band; must be above frequencyLm',
                       'gainL': 'Gain of the low band as an amplitude (1 = unchanged, up to 16)',
                       'gainM': 'Gain of the middle band as an amplitude (1 = unchanged, up to 16)',
                       'gainH': 'Gain of the high band as an amplitude (1 = unchanged, up to 16)'}},
    'hilbert.linear.33': {
        'desc': 'Puts out two copies of the signal that are 90 degrees apart in phase, as needed for frequency shifting '
                'and for measuring an envelope.',
        'messages': {'clear': CLEAR}},
    'limiter': {
        'desc': 'Keeps a signal below the threshold. It looks ahead and turns the level down smoothly before a peak comes, '
                'so the output is later by the lookahead time. Sound below the threshold is not changed.',
        'messages': {'clear': 'Forget the stored samples and the current gain reduction'},
        'attributes': {'threshold': 'Highest level in decibels (0 = full scale)',
                       'preamp': 'Gain in decibels before the limiter', 'postamp': 'Gain in decibels after the limiter',
                       'lookahead': 'Number of samples to look ahead, 1 to 511; the output is later by as many samples',
                       'release': 'Time in milliseconds to go back to full level after a peak',
                       'mode': 'How the level comes back: exponential or linear',
                       'dcBlocker': 'When on (1), a constant offset is removed from the signal first'}},
    'mixer': {
        'desc': 'Mixes the channels of one multichannel signal: each input channel goes to each output channel with its '
                'own gain.',
        'messages': {'clear': 'Set all gains to zero (silence)',
                     'setGain': 'Set one gain in decibels: input channel, output channel (both from 0), gain',
                     'setLinearGain': 'Set one gain as an amplitude: input channel, output channel (both from 0), gain',
                     'setMidiGain': 'Set one gain as a MIDI value (100 = 0 dB): input channel, output channel (both from '
                                    '0), gain'},
        'attributes': {'numInputs': 'Number of input channels', 'numOutputs': 'Number of output channels',
                       'interpolated': 'When on (1), a new gain is reached smoothly over one signal vector, without clicks'}},
    'multimixer': {
        'desc': 'Mixes whole multichannel signals: each inlet goes to each outlet with its own gain. The arguments are '
                'the number of inlets and outlets.',
        'messages': {'clear': 'Set all gains to zero (silence)',
                     'setGain': 'Set one gain in decibels: inlet, outlet (both from 0), gain',
                     'setLinearGain': 'Set one gain as an amplitude: inlet, outlet (both from 0), gain',
                     'setMidiGain': 'Set one gain as a MIDI value (100 = 0 dB): inlet, outlet (both from 0), gain'},
        'attributes': {'numInputs': 'Number of multichannel inputs', 'numOutputs': 'Number of multichannel outputs'}},
    'net.receive': {
        'desc': 'Receives messages sent over the network by jcom.net.send and puts them out.',
        'attributes': {'port': 'Network port to listen on', 'mode': 'Network protocol: udp or tcp'}},
    'net.send': {
        'desc': 'Sends messages over the network, to jcom.net.receive or another program. It does not write the OSC '
                'format, so udpreceive cannot read them.',
        'messages': {'send': 'Send the rest of the message over the network'},
        'attributes': {'address': 'Network address of the receiver, e.g. 127.0.0.1 for this computer',
                       'port': 'Network port of the receiver', 'mode': 'Network protocol: udp or tcp'}},
    'noise': {
        'desc': 'Generates noise of different colors, independent on each channel.',
        'attributes': {'mode': 'white (equally loud at all frequencies), pink (3 dB less per octave), brown (6 dB less), '
                               'blue (3 dB more) or gauss (white, with normally distributed values)',
                       'gain': 'Gain in decibels', 'mean': 'Average value of the samples (mode gauss only)',
                       'std': 'Standard deviation of the samples, how far they spread (mode gauss only)'}},
    'onepole': {
        'desc': 'A very simple filter with a slope of 6 dB per octave, also good for smoothing control signals.',
        'messages': {'clear': CLEAR},
        'attributes': {'frequency': 'Cutoff frequency in Hz',
                       'coefficient': 'The filter coefficient itself (0 to 1), instead of frequency',
                       'mode': 'lowpass or highpass'}},
    'overdrive': {
        'desc': 'Saturates a signal like an overdriven amplifier.',
        'messages': {'clear': CLEAR},
        'attributes': {'drive': 'Amount of distortion, from 1 (hardly any) to 10',
                       'preamp': 'Gain in decibels before the distortion',
                       'mode': 'Curve of the distortion: 0 or 1 (sine shaped)',
                       'dcBlocker': 'When on (1), a constant offset is removed from the result'}},
    'panorama': {
        'desc': 'Places a mono signal between left and right, or changes the balance of a stereo signal. The argument 1 '
                'or 2 chooses mono or stereo input.',
        'attributes': {'position': 'Position from -1 (left) over 0 (center) to 1 (right)',
                       'shape': 'Curve of the panning: equalPower, squareRoot or linear',
                       'mode': 'lookup (read the curve from a table: faster) or calculate'}},
    'phasor': {
        'desc': 'Generates a repeating ramp from 0 to 1, like phasor~.',
        'attributes': {'frequency': 'Number of ramps per second (Hz)', 'phase': 'Current position in the ramp, 0 to 1',
                       'gain': 'Gain in decibels', 'offset': 'Value added to the signal'}},
    'pulsesub': {
        'brief': 'Chop a signal into repeating pulses',
        'desc': 'Repeats an envelope and applies it to the level of the input signal, which gives a rhythmic pulse '
                '(amplitude gating).',
        'attributes': {'frequency': 'Number of pulses per second (Hz)',
                       'length': 'Part of the pulse in which the envelope is on (0 to 1)',
                       'attack': 'Attack time of each pulse in milliseconds',
                       'decay': 'Decay time of each pulse in milliseconds',
                       'sustain': 'Sustain level of each pulse in decibels',
                       'release': 'Release time of each pulse in milliseconds',
                       'mode': 'Curve of the envelope: linear, exponential or hybrid',
                       'trigger': 'Trigger of the envelope inside; the pulses set it themselves'}},
    'ramp': {
        'desc': 'Moves from a start value to a destination value in a given time. Setting rampTime starts the ramp.',
        'messages': {'stop': 'Stop the ramp and keep the value it has reached',
                     'rampTimeInSamples': 'Set the ramp time in samples and start the ramp'},
        'attributes': {'startValue': 'Value the ramp starts from', 'destinationValue': 'Value the ramp goes to',
                       'rampTime': 'Duration in milliseconds; setting it starts the ramp',
                       'mode': 'sample (a new value for every sample) or vector (one value per signal vector: '
                               'cheaper)'}},
    'resample': {
        'desc': 'Processes the objects before it at half or double the sample rate and vector size, e.g. to distort with '
                'less aliasing.',
        'attributes': {'direction': 'up (double the sample rate) or down (half of it)',
                       'mode': 'Filter for the conversion: staircase (repeat or leave out samples), third, fifth or ninth '
                               '(halfband filters of that order)'}},
    'soundfile.player': {
        'desc': 'Plays a sound file with any number of channels; the output gets as many channels as the file has.',
        'messages': {'pause': 'Stop playing and keep the position', 'resume': 'Go on playing from that position'},
        'attributes': {'filePath': 'Sound file to open: a file in the search path or a full path',
                       'play': '1 plays from the start, 0 stops', 'loop': 'When on (1), the file starts again at its end',
                       'seek': 'Go to this position in milliseconds and play',
                       'duration': 'Length of the file in seconds (read only)',
                       'numChannels': 'Number of channels of the file (read only)',
                       'title': 'Title stored in the file (read only)', 'artist': 'Artist stored in the file (read only)',
                       'date': 'Date stored in the file (read only)',
                       'annotation': 'Comment stored in the file (read only)'}},
    'soundfile.recorder': {
        'desc': 'Records a multichannel signal to a sound file. An object that requests the signal, such as '
                'jcom.unpack≈, has to follow it.',
        'attributes': {'filePath': 'Full path of the file to write', 'record': '1 starts the recording, 0 ends it and '
                                                                             'closes the file',
                       'format': 'File format, e.g. WAV-24bit, AIFF-16bit or FLAC',
                       'length': 'Length of the recording in milliseconds; 0 = until record 0',
                       'numChannels': 'Number of channels that are recorded (read only)'}},
    'spat': {
        'desc': 'Distributes the channels of a multichannel signal (the sources) over loudspeakers with one of four methods. '
                'New gains and positions are reached smoothly over one signal vector, except with spat.thru.',
        'messages': {'getSpatFunctions': 'Output the names of the methods from the dumpout outlet',
                     'getFunctionParameters': 'Output the names of the parameters of the current method',
                     'getFunctionParameter': 'Output the value of the parameter with this name',
                     'setFunctionParameter': 'Set a parameter of the current method: name, value. spat.dbap has rolloff (dB '
                                             'that the level drops when the distance doubles, 6 at the start) and '
                                             'sourceWidths (one number for each source: 0 = a point, larger = spread over '
                                             'more loudspeakers). They start again when the method changes',
                     'setGain': 'spat.matrix: set one gain in decibels: source, loudspeaker (both from 0), gain. Gains are '
                                'kept while another method is used',
                     'setLinearGain': 'spat.matrix: set one gain as an amplitude: source, loudspeaker (both from 0), gain',
                     'setMidiGain': 'spat.matrix: set one gain as a MIDI value (100 = 0 dB): source, loudspeaker (both from '
                                    '0), gain',
                     'clear': 'spat.matrix: set all gains to zero, as at the start (silence)'},
        'attributes': {'spatFunction': 'Method: spat.thru (each source to the loudspeaker of the same number), '
                                       'spat.matrix (gains set by hand), spat.dbap (the nearer a loudspeaker, the louder; '
                                       'the power stays the same) or spat.snap (only the nearest loudspeaker)',
                       'sourceCount': 'Number of sources. spat.thru follows the incoming signal instead; with the '
                                      'other methods further channels are silent',
                       'destinationCount': 'Number of loudspeakers (output channels)',
                       'sourcePositions': 'Positions of the sources: x, y, z for each, for spat.dbap and spat.snap. A source '
                                          'that is not in the list is at 0, 0, 0',
                       'destinationPositions': 'Positions of the loudspeakers: x, y, z for each, for spat.dbap and spat.snap. One that '
                                               'is not in the list is at 0, 0, 0'}},
    'trajectory': {
        'desc': 'Generates the coordinates of a path in the plane or in space as a signal with 2 or 3 channels (x, y, '
                'z), e.g. to move a sound. It runs by itself (mode phasor) or on request (mode ramp).',
        'messages': {'getTypes': 'Output the names of all paths from the dumpout outlet',
                     'getCurrentType': 'Output the name of the current path from the dumpout outlet',
                     'getCurrentAttributeNames': 'Output which of a, b, c, deltaX, deltaY and deltaZ the current path uses',
                     'ramp': 'Run along the path once (mode ramp): [start,] end and time in milliseconds, then '
                             'optionally the name of the path',
                     'reset': 'Go back to the start of the path'},
        'attributes': {'type': 'Path, e.g. linear.2D, circular.2D, spherical.spiral.3D; getTypes lists them',
                       'mode': 'phasor (runs again and again with frequency) or ramp (runs when the message ramp comes)',
                       'frequency': 'Rounds per second (mode phasor)',
                       'a': 'First parameter of the path (its meaning depends on the type)',
                       'b': 'Second parameter of the path', 'c': 'Third parameter of the path',
                       'deltaX': 'Phase offset of the x coordinate in radians',
                       'deltaY': 'Phase offset of the y coordinate in radians',
                       'deltaZ': 'Phase offset of the z coordinate in radians'}},
    'waveshaper': {
        'desc': 'Distorts a signal by sending each sample through a curve.',
        'attributes': {'shape': 'Curve: atan, sin, sigmoid or poly1 (a polynomial)',
                       'strength': 'Amount of distortion'}},
    'WindowFunction': {
        'desc': 'Multiplies each signal vector with a window function, or sends each sample through it.',
        'messages': {'getFunctions': 'Output the names of all windows from the dumpout outlet',
                     'setParameter': 'Set a parameter of the current window: name, value (e.g. alpha of kaiser)'},
        'attributes': {'function': 'Window, e.g. rectangular, hanning, hamming, blackman, kaiser',
                       'mode': 'apply (multiply the vector with the window), generate (calculate each sample from the '
                               'input as position) or lookup (the same from a table: faster)',
                       'numPoints': 'Size of the table for the modes lookup and apply',
                       'padding': 'Number of zeros at each end of the vector in the mode apply'}},
}

PATCHING = {'patching_rect': 'Position and size of the box in the patching view (Max standard attribute)',
            'patching_size': 'Size of the box in the patching view (Max standard attribute)',
            'fontname': 'Font of the text (Max standard attribute)',
            'fontsize': 'Font size of the text (Max standard attribute)',
            'bgcolor': 'Color of the background', 'bordercolor': 'Color of the border',
            'textcolor': 'Color of the text'}
DEVICE = 'Name of the MIDI device; getAvailableDeviceNames lists them'
DEVICES = 'Output the names of the available MIDI devices from the dumpout outlet'
OPERATORS = ('Operation: + - * / % > >= == != <= < with the operand, or a function of the input alone: abs acos asin '
             'atan ceil cos cosh exp floor log log10 sin sinh sqrt tan tanh')


def box(*names):
    """The texts of the box attributes the object really has."""
    return {n: PATCHING[n] for n in names}


VALUE_MESSAGES = {   # jcom.parameter and jcom.message: param_int, param_float ... of the same source
    'bang': 'Send out the current value again', 'int': 'Set the value (converted to the type of the parameter) and send '
                                                       'it out',
    'float': 'Set the value (converted to the type of the parameter) and send it out',
    'list': 'Set the value with a list. "value ramp milliseconds" moves to the value in that time',
    'symbol': 'Set the value to a symbol (type string or generic)',
    'anything': 'Set the value to a symbol, with more values after it if the type allows a list',
    '+': 'Add this number to the value', '-': 'Subtract this number from the value',
    'value/inc': 'Raise the value by one step (value/stepsize), or by this many steps',
    'value/dec': 'Lower the value by one step (value/stepsize), or by this many steps',
    'view/refresh': 'Show the current value in the user interface again, also while view/freeze is on',
    'dump': 'Report the value and all attributes to the hub of the module',
    'reset': 'Go back to the default value (value/default)'}
SEND = {m: 'Send this to every jcom.receive with the same name' for m in ('bang', 'int', 'float', 'list', 'anything')}
VIMIC = ('; the sound changes at the next bang, or at once with directBang 1')

OBJECTS = {
    'jcom.dataspace#': {'brief': 'Convert units between Jamoma Graph objects'},
    'jcom.net.receive': {'attributes': {'bypass': None}, 'in': ['Messages and attributes'], 'out': ['Messages received from the network', 'dumpout']},
    'jcom.net.send': {'attributes': {'bypass': None}, 'in': ['Messages (send) and attributes']},
    'jcom.append#': {
        'brief': 'Add an entry to a Jamoma Graph dictionary',
        'desc': 'Adds an entry (key and value) to each dictionary that comes in from another Jamoma Graph (#) object and '
                'passes it on.',
        'attributes': {'key': 'Name of the entry to add', 'value': 'Value of the entry'},
        'in': ['Dictionary from another # object'], 'out': ['Dictionary with the entry added']},
    'jcom.balance~': {
        'messages': {'clear': CLEAR},
        'attributes': {'bypass': COMMON_ATTRIBUTES['bypass'],
                       'frequency': 'Cutoff frequency in Hz of the filter that measures the levels: lower = slower and '
                                    'smoother adjustment'}},
    'jcom.cubicInterpolate': {
        'desc': 'Gives smooth values between single numbers that come in slowly: each bang puts out the next point of a '
                'curve through the last four numbers.',
        'messages': {'bang': 'Go on by one step and put out the value of the curve there; the second outlet sends a '
                             'bang when the next number is needed',
                     'int': 'Next number the curve goes to (gives no output)',
                     'float': 'Next number the curve goes to (gives no output)',
                     'clear': 'Forget all numbers; the next bang asks for a new one'},
        'attributes': {'step': 'Part of the way to the next number that one bang covers (0 to 1)'}},
    'jcom.cuemanager': {
        'brief': 'Keep, edit and recall cues',
        'desc': 'Keeps a list of cues as text. Each cue holds messages with values, waiting times, ramps and comments. '
                'trigger sends a cue out, edit opens it in a text window. A key cue holds all values, a normal cue only '
                'the changes since the cue before it. In the messages a cue is given by its number (from 1) or name; '
                'temp is a cue for temporary use, filled by the lines sent to the object.',
        'messages': {'bang': 'Send out the current cue, or open it in the text window if the last message was edit',
                     'int': 'Go to the cue with this number and do the same as bang',
                     'temp': 'Send out or edit the temporary cue',
                     'triggerK': 'Like trigger, but also sends the cues since the last key cue, so that all values are '
                                 'right',
                     'new': 'Delete all cues and start a new cue list',
                     'writeagain': 'Save the cue list to the same file again',
                     'write': 'Save the cue list as a text file; without a name a dialog asks for it',
                     'doramp': 'Use the ramps of the cues (1) or jump to the values at once (0)',
                     'set_name': 'Give a cue a new name: cue, name',
                     'insert': 'Put the temporary cue into the list before this cue',
                     'replace': 'Put the temporary cue in the place of this cue',
                     'clear': 'Empty this cue (it stays in the list), or the temporary cue with temp',
                     'recall': 'Collect in the temporary cue all that is needed to come from the current cue to this one',
                     'optimize': 'Remove from a cue all lines that change nothing against the cues before it',
                     'difference': 'Keep in the temporary cue only what differs from this cue',
                     'anything': 'Add this line to the temporary cue; a line that starts with CUE or KEYCUE starts a '
                                 'new temporary cue'},
        'in': ['Messages (cues are given by number or name)'],
        'out': ['Lines of the cue that is triggered', 'Information about the cue list and what was done with it']},
    'jcom.dataspace': {'messages': {m: 'Convert this from the input unit to the output unit and put it out'
                                    for m in ('int', 'float', 'list')}},
    'jcom.dbap': {'messages': {
        'src_weight': 'Weight of each loudspeaker for one source: source, then one number (0 or more) per loudspeaker. '
                      'With 0 the source does not use that loudspeaker',
        'hull': 'When on (1), a source outside the loudspeakers is treated as if it were on the edge of their area',
        'view': 'Output a picture of the level around a source as a Jitter matrix: loudspeaker (or all), source',
        'view_update': 'When on (1), the picture is sent again after each change',
        'view_size': 'Width and height of the picture in cells',
        'view_start': 'Coordinates of the first corner of the area shown in the picture, as decimals',
        'view_end': 'Coordinates of the opposite corner of the area shown in the picture, as decimals'}},
    'jcom.dbapBformat': {
        'messages': {'blur': 'Spread of a source over the loudspeakers: source, blur (above 0; larger = wider)',
                     'blurall': 'Set the same blur for all sources',
                     'polarity': 'Directivity used to decode a source: source, 0 (all directions) to 1 (cardioid)',
                     'polarityall': 'Set the same polarity for all sources',
                     'src_position': 'Position of a source: source, x, y, z',
                     'dst_position': 'Position of a loudspeaker: loudspeaker, x, y, z',
                     'src_gain': 'Gain of a source as an amplitude: source, gain (1 = unchanged)',
                     'src_weight': 'Weight of each loudspeaker for one source: source, then one number (0 or more) per '
                                   'loudspeaker',
                     'master_gain': 'Gain of all sources together as an amplitude',
                     'src_mute': 'Mute a source: source, 1 (mute) or 0'},
        'attributes': {'num_sources': 'Number of sources', 'num_destinations': 'Number of loudspeakers',
                       'rolloff': 'How much quieter a source gets when its distance doubles, in decibels (6 = open air, '
                                  '3 to 5 = room)',
                       'vicinity': 'Distance from a loudspeaker within which the directivity of a source fades to all '
                                   'directions (above 0)'}},
    'jcom.dcblocker≈': {'desc': 'Removes a constant offset (DC) from a multichannel signal.',
                        'messages': {'clear': CLEAR}, 'attributes': {'bypass': COMMON_ATTRIBUTES['bypass']}},
    'jcom.envexp': {
        'messages': {'bang': 'Calculate nothing new, only put out the envelope again (to line~)',
                     'float': 'Set the amplitude and put out the envelope'},
        'attributes': {'attack': 'Attack time in milliseconds', 'amplitude': 'Highest value of the envelope',
                       'decayrate': 'Speed of the decay in decibels per second',
                       'threshold': 'Level in decibels (below 0) at which the envelope ends and goes to 0',
                       'steal': 'When off (0), the envelope starts with a jump to 0; when on (1), it goes on from the '
                                'value line~ has'}},
    'jcom.filter~': {
        'messages': {'getTypes': CLASSES['filter']['messages']['getTypes'], 'clear': CLEAR},
        'attributes': {'bypass': COMMON_ATTRIBUTES['bypass'], **CLASSES['filter']['attributes'],
                       'mode': 'Mode of a filter type that has several (e.g. lowpass, highpass or bandpass of svf)'}},
    'jcom.folder': {'messages': {'make': 'Create a folder: full path of the new folder. The dumpout outlet sends a bang '
                                         'when it is done'}},
    'jcom.gain%': {
        'brief': 'Multiply every value of a matrix',
        'desc': 'Multiplies each cell of a Jitter matrix by gain. Works with every matrix type and any number of planes.',
        'attributes': {'gain': 'Number each cell is multiplied by (1 = unchanged)'},
        'in': ['Jitter matrix, messages'], 'out': ['Jitter matrix with the gain applied', 'dumpout']},
    'jcom.gain~': {
        'attributes': {'bypass': 'When on (1), the dry signal passes through unchanged',
                       'mix': 'Mix in percent: 0 = only the dry, 100 = only the wet signal',
                       'gain': 'Gain in decibels, after the mix'}},
    'jcom.gang': {
        'brief': 'Keep objects on the same value',
        'desc': 'Connects up to four objects (e.g. a number box, a pattr object and a display) so that a change of one is '
                'sent to all others, without a loop. A value equal to the last one is ignored.',
        'messages': {m: 'New value from the object at this inlet; goes to all outlets except the one for that object'
                     for m in ('int', 'float', 'list')}},
    'jcom.hub': {'messages': {
        'anything': 'A message for a parameter of the module, starting with its name (e.g. /gain -6.); * addresses all '
                    'parameters, name:/attribute one attribute of a parameter',
        'refreshSubscriptions': 'Look for the parameters, messages and returns of the module again',
        '(anything)': None, 'private': None, 'return': None, '__feedback__': None,
        'alias': 'Give the module another OSC name; without a name it gets its own back',
        'alias/remove': 'Remove the other name set with alias',
        'name:/get': 'Report the OSC name of the module', 'module_name:/get': 'Report the OSC name of the module',
        'core_module_name:/get': 'Report the name of the module file (jmod.*)',
        'parameter_names:/dump': 'List the names of all parameters of the module',
        'message_names:/dump': 'List the names of all messages of the module',
        'return_names:/dump': 'List the names of all returns of the module',
        '*_names:/dump': 'List the names of all parameters, messages and returns of the module'}},
    'jcom.in': {
        'messages': {'open': 'Open the patcher of the algorithm (the algorithm/type patcher), or send open to the '
                             'algorithm',
                     **{m: 'Passes to the outlet of the same number, unless the module is muted, frozen or bypassed'
                        for m in ('bang', 'int', 'float', 'list', 'anything')}},
        'attributes': {'num_inputs': 'Number of inlets (set by the argument)',
                       'algorithm/type': 'How the algorithm of the module is built: patcher, poly~, blue or jitter. It '
                                         'decides how it is opened and muted'}},
    'jcom.info≈': {'messages': {'bang': 'Report number of channels, sample rate, vector size and more again'}},
    'jcom.init': {},
    'jcom.iter#': {
        'brief': 'Put out the entries of a Jamoma Graph dictionary',
        'desc': 'Takes each dictionary that comes in from another Jamoma Graph (#) object apart and puts out its entries '
                'one by one as Max messages: the schema, then each key with its value.',
        'in': ['Dictionary from another # object'], 'out': ['Key and value of each entry']},
    'jcom.js_systeminfo': {},
    'jcom.map': {
        'messages': {'int': 'Send this number through the function and put out the result',
                     'float': 'Send this number through the function and put out the result',
                     'list': 'Send each number of the list through the function and put out the list of results',
                     'parameter': 'Set a parameter of the current function: name, value',
                     'functions.get': 'Send the names of all functions to the dumpout outlet (for a menu)'}},
    'jcom.message': {'messages': {m: t for m, t in VALUE_MESSAGES.items() if m != 'reset'},
                     'attributes': {'name': 'OSC name of the message in its module'}},
    'jcom.meter~': {
        'messages': {'set': 'Show this level (amplitude) without a signal'},
        'attributes': {**box('patching_rect', 'patching_size', 'bgcolor'), 'orientation': 'Automatic (by the shape of the box), Horizontal or Vertical',
                       'defeat': 'When on (1), the meter stands still and needs no processing time'}},
    'jcom.midi.filter#': {
        'brief': 'Let only one kind of MIDI event through',
        'desc': 'Lets only the MIDI events of one type through and turns them into note dictionaries (note number, '
                'velocity, channel) for other Jamoma Graph (#) objects.',
        'attributes': {'type': 'Type of event that passes: note'},
        'in': ['MIDI events from jcom.midi.in#'], 'out': ['Note dictionaries']},
    'jcom.midi.format#': {
        'brief': 'Turn note dictionaries into MIDI events',
        'desc': 'Turns the note dictionaries (note number, velocity, channel) of other Jamoma Graph (#) objects into MIDI '
                'events for jcom.midi.out#. The opposite of jcom.midi.filter#.',
        'in': ['Note dictionaries'], 'out': ['MIDI events for jcom.midi.out#']},
    'jcom.midi.in#': {
        'brief': 'Receive MIDI for Jamoma Graph objects',
        'desc': 'Receives MIDI from a device and sends each event as a dictionary to other Jamoma Graph (#) objects, e.g. '
                'jcom.midi.filter#.',
        'messages': {'getAvailableDeviceNames': DEVICES}, 'attributes': {'device': DEVICE},
        'in': ['Messages and attributes'], 'out': ['MIDI events for # objects']},
    'jcom.midi.out#': {
        'brief': 'Send MIDI from Jamoma Graph objects',
        'desc': 'Sends the MIDI events of other Jamoma Graph (#) objects, e.g. jcom.midi.format#, to a device.',
        'in': ['MIDI events from # objects, messages'],
        'messages': {'getAvailableDeviceNames': DEVICES}, 'attributes': {'device': DEVICE}},
    'jcom.op#': {'attributes': {'operator': OPERATORS, 'operand': 'Second number of the operation'}},
    'jcom.op~': {'attributes': {'operator': OPERATORS, 'operand': 'Second number of the operation, if no signal is '
                                                                 'connected to the right inlets'}},
    'jcom.op≈': {'attributes': {'operator': OPERATORS, 'operand': 'Second number of the operation, if no signal is '
                                                                 'connected to the right inlet'}},
    'jcom.oscinstance': {
        'messages': {m: 'Not an OSC message: goes unchanged to the last outlet' for m in ('bang', 'int', 'float', 'list')}},
    'jcom.oscroute': {
        'messages': {**{m: 'Not an OSC message: goes unchanged to the last outlet' for m in
                        ('bang', 'int', 'float', 'list')},
                     'anything': 'A message that starts with one of the names goes to the outlet of that name, without the '
                                 'name; all others go to the last outlet. At the second inlet: sets the first name'}},
    'jcom.out': {
        'attributes': {'num_outputs': 'Number of outlets (set by the argument)'},
        'messages': {'anything': 'Result of the algorithm: passes to the outlet of the same number; kept, so '
                                          'that it can be repeated while the module is frozen'}},
    'jcom.pack#': {
        'brief': 'Turn Max messages into Jamoma Graph dictionaries',
        'desc': 'Turns each Max message into a dictionary for Jamoma Graph (#) objects. jcom.unpack# does the opposite.',
        'messages': {'int': 'Send a dictionary with this number', 'float': 'Send a dictionary with this number',
                     'list': 'Send a dictionary with this list',
                     'anything': 'Send a dictionary with this symbol, or with a list if more values follow',
                     'message': 'Send a message to the # objects behind: name, then its arguments',
                     'attribute': 'Set an attribute of the # objects behind: name, then its value'},
        'in': ['Numbers, lists and symbols to pack'], 'out': ['Dictionaries for # objects']},
    'jcom.pack≈': {'desc': 'Joins several MSP signals (one per inlet) into one multichannel signal for Jamoma AudioGraph '
                           '(≈) objects. The argument sets the number of inlets.'},
    'jcom.parameter': {'messages': VALUE_MESSAGES,
                       'attributes': {'name': 'OSC name of the parameter in its module'}},
    'jcom.paramui': {
        'attributes': {**box('patching_rect', 'fontname', 'fontsize'), 'type': 'Data type: decimal, integer, string or boolean',
                       'ramp/drive': 'What drives ramps: none, scheduler, queue or async',
                       'ramp/function': 'Shape of the ramps, e.g. linear or cosine',
                       'range/bounds': 'Lowest and highest value',
                       'dataspace': 'Kind of quantity, e.g. gain, pitch or time; decides which units are possible'},
        'in': ['Values and messages for the parameter'], 'out': None},
    'jcom.pass': {'messages': {m: 'Goes to the outlet whose argument is equal to it (a list: to its first item), else '
                                  'to the last outlet' for m in ('int', 'float', 'list')}},
    'jcom.push': {
        'messages': {'bang': 'Calculate the next position from force, speed and friction and put it out',
                     'force': 'Push the object: one number per dimension; works at the next bang',
                     'position': 'Put the object at this place and stop it: one number per dimension',
                     'clear': 'Put the object back to 0 and stop it'},
        'attributes': {'friction': 'How fast the object slows down by itself (between 0 and 1)',
                       'dimensions': 'Number of dimensions (1 or more)',
                       'size': 'Size of the space around 0, one number per dimension (20 = from -10 to 10)',
                       'boundary': 'What happens at the edge: none, clip (stays there), wrap (comes in on the other side), '
                                   'bounce, or repel (is pushed back near the edge)'}},
    'jcom.ramp': {
        'desc': 'Moves from the current value to a new one in a given time, as a line or with another curve (function). '
                'The message "value ramp milliseconds" starts it; drive sets what sends out the steps.',
        'messages': {'bang': 'Calculate and put out the next value now (for the drive that waits for a bang)',
                     'int': 'Jump to this value and put it out', 'float': 'Jump to this value and put it out',
                     'list': 'Jump to these values; "value ramp milliseconds" moves there in that time',
                     'set': 'Set the value the next ramp starts from, without output',
                     'stop': 'Stop the ramp',
                     'attrset': 'Set an attribute of the ramp drive: name, value',
                     'attrget': 'Output an attribute of the ramp drive from the dumpout outlet',
                     'function.parameter': 'Set a parameter of the ramp function: name, value',
                     'function.parameter.get': 'Output a parameter of the ramp function from the dumpout outlet',
                     'drives.get': 'Send the names of all drives to the dumpout outlet (for a menu)',
                     'functions.get': 'Send the names of all functions to the dumpout outlet (for a menu)',
                     'clock': 'Use the setclock object with this name as the time of the ramp'},
        'attributes': {'drive': 'What sends out the steps of a ramp: scheduler, queue, async (one step per bang) or none; '
                                'drives.get lists them',
                       'function': 'Shape of the ramp, e.g. linear or cosine; functions.get lists them'},
        'in': ['Value, or value ramp milliseconds']},
    'jcom.receive': {
        'desc': 'Receives what any jcom.send with the same name sends. Modules report under the name '
                'jcom.remote.module.from, so it can listen to all modules.',
        'attributes': {'name': 'Name that connects it with jcom.send'},
        'in': ['Messages (name)'], 'out': ['What was sent', 'dumpout']},
    'jcom.receive~': {
        'messages': {'bang': 'Send the names of all modules that can be a target to the dumpout outlet (for a menu)'},
        'attributes': {'target': 'OSC name of the module to take the audio from, e.g. /degrade~'}},
    'jcom.remote': {'messages': {
        **{m: 'New value from the user interface; goes to the parameter of the module' for m in
           ('int', 'float', 'list', 'anything')},
        'jit_matrix': 'Passes a Jitter matrix to the outlet (preview of a video module)',
        'jit_gl_texture': 'Passes a Jitter texture to the outlet (preview of a video module)',
        'setcallback': None}},
    'jcom.return': {'messages': {
        'bang': 'Report the name of the return without a value to the world outside the module',
        'int': 'Report this value (converted to the type and limited to the range of the return)',
        'float': 'Report this value (converted to the type and limited to the range of the return)',
        'list': 'Report this list, or only its first item if the type is a single value',
        'anything': 'Report this symbol, with the values after it if the type allows a list',
        'dump': 'Report all attributes of the return to the hub of the module',
        'dataspace/get': 'Output the dataspace from the dumpout outlet',
        'dataspace/unit/get': 'Output the unit from the dumpout outlet',
        'enable/get': 'Output whether the return is on from the dumpout outlet', 'update_name': None}},
    'jcom.route': {
        'messages': {'bang': 'Take over the search words again; gives no output',
                     'list': 'Goes unchanged to the left outlet if it contains one of the search words at the place they '
                             'have, else to the right outlet',
                     'anything': 'Goes unchanged to the left outlet if it contains one of the search words at the place '
                                 'they have, else to the right outlet'},
        'attributes': {'searchstring': 'Word to look for (several words form one text with spaces)',
                       'searchpositions': 'Places in the message where the word may stand, counted from 1',
                       'partialmatch': 'When on (1), it is enough that a word of the message starts with the search word'},
        'in': ['Message to check']},
    'jcom.savebang': {
        'desc': 'Sends a bang when the patcher it sits in is saved, e.g. to update something in the patcher just before.',
        'out': ['Bang when the patcher is saved']},
    'jcom.send': {
        'desc': 'Sends messages to every jcom.receive with the same name. Modules listen to the name '
                'jcom.remote.module.to: a message such as /degrade~/bitdepth 8 reaches the parameter of that module.',
        'messages': SEND, 'attributes': {'name': 'Name that connects it with jcom.receive'},
        'in': ['Messages to send']},
    'jcom.send~': {
        'messages': {'bang': 'Send the names of all modules that can be a target to the dumpout outlet (for a menu)'},
        'attributes': {'target': 'OSC name of the module to send the audio to, e.g. /degrade~'}},
    'jcom.stats': {'messages': {m: 'Add this number to the statistics and put out the results' for m in ('int', 'float')}},
    'jcom.stencil%': {
        'brief': 'Average the neighbours of each cell of a matrix',
        'desc': 'Replaces each cell of a two-dimensional Jitter matrix by the average of four neighbours at the distance '
                'stepSize (left, right, above, below), which blurs the picture. Similar to jit.avg4, the help file shows '
                'both side by side.',
        'attributes': {'stepSize': 'Distance in cells between the points of the stencil: columns, rows',
                       'edges': 'What cells outside the matrix count as: zero, or clip (the cell at the edge)'},
        'in': ['Jitter matrix, messages'], 'out': ['Jitter matrix', 'dumpout']},
    'jcom.textslider': {
        'messages': {'bang': 'Put out the current value', 'int': 'Set the value and put it out',
                     'float': 'Set the value and put it out', 'set': 'Show this value without output'},
        'attributes': {**PATCHING, 'fgcolor': 'Color of the part left of the value',
                       'knobcolor': 'Color of the line at the current value', 'range': 'Lowest and highest value',
                       'textpos': 'Position of the text in the box: x, y in pixels'},
        'in': ['Value'], 'out': ['Value']},
    'jcom.ui': {
        'attributes': {**box('patching_rect', 'fontname', 'fontsize', 'bgcolor', 'bordercolor', 'textcolor'),
                       'headercolor': 'Color of the title bar',
                       'has_panel': 'Show the button that opens the inspector of the module',
                       'has_mute': 'Show the mute button', 'is_muted': 'The module is muted',
                       'has_bypass': 'Show the bypass button', 'is_bypassed': 'The module is bypassed',
                       'has_freeze': 'Show the freeze button (video modules)', 'is_frozen': 'The module is frozen: its '
                                                                                         'output stands still',
                       'has_preview': 'Show the preview button (video modules)', 'is_previewing': 'The preview is on',
                       'has_gain': 'Show the gain control', 'gain': 'Gain shown in the title bar, as a MIDI value',
                       'has_mix': 'Show the mix control', 'mix': 'Mix shown in the title bar, in percent',
                       'module_name': 'OSC name of the module, shown in the title bar',
                       'ui_is_frozen': 'The user interface does not follow the values (saves processing time)'},
        'in': ['Messages from the hub of the module']},
    'jcom.unpack#': {'brief': 'Turn Jamoma Graph dictionaries into Max messages'},
    'jcom.vimic~': {
        'messages': {
            'bang': 'Calculate the delays and gains for the positions and settings given since the last bang',
            'sourcePosAbs': 'Position of the source in meters from the center of the room: x, y, z' + VIMIC,
            'sourcePos': 'Position of the source relative to the room: x, y, z from -1 (wall) to 1 (opposite wall)' + VIMIC,
            'reflGain': 'Gain of the direct sound (0), the first (1) or second (2) reflections: number, amplitude 0 to 8',
            'micPos': 'Position of a virtual microphone in meters: [microphone,] x, y, z; without a number for all' + VIMIC,
            'micAngle': 'Direction of a microphone in degrees: microphone, azimuth, elevation' + VIMIC,
            'directivity': 'Directivity of a microphone: [microphone,] 0 (figure of eight) to 1 (all directions), 0.5 = '
                           'cardioid' + VIMIC,
            'micGain': 'Gain of a microphone as an amplitude: [microphone,] gain' + VIMIC,
            'roomSize': 'Size of the room in meters: width, depth, height' + VIMIC,
            'disPow': 'How fast the sound gets quieter with distance (distModel 1): [microphone,] power' + VIMIC,
            'dirPow': 'How sharp the directivity is: [microphone,] whole number (1 = normal)' + VIMIC,
            'dbUnit': 'Loss in decibels per meter, 0 to 60 (distModel 2): [microphone,] decibels' + VIMIC,
            'temperature': 'Air temperature in degrees Celsius; sets the speed of sound',
            'minSensi': 'Lowest sensitivity of the microphones, 0 to 1; used while minSensiFlag is on',
            'directBang': 'When on (1), each new setting is calculated at once, without a bang',
            'micPolarity': '1: microphones may turn the phase (gain -1 to 1), 0: gain 0 to 1 only',
            'distModel': 'How the level falls with distance: 1 (power, see disPow) or 2 (decibels per unit, see dbUnit)',
            'renderType': 'Kind of calculation: 0 off, 1 ViMiC with one filter for all walls, 2 only levels (amplitude '
                          'panning), 3 delays without Doppler effect, 4 as 3 with a filter for each wall, 5 ViMiC with a '
                          'filter for each wall, 6 delays in whole samples (nothing moves)',
            'report': 'When on (1), changed settings are written to the console',
            'sourceYaw': 'Direction the source faces, in degrees',
            'renderintervall': 'Number of audio blocks over which a change is spread; larger = smoother and slower',
            'sourceDirectivityFlag': 'When on (1), the source is louder in some directions (see getDirTable)',
            'normalizeSensiFlag': 'When on (1), the gains are scaled so that the overall level stays the same',
            'minimumDelayFlag': 'When on (1), the delay all microphones share is removed (less latency)',
            'minSensiFlag': 'When on (1), no microphone gets less sensitive than minSensi',
            'xFadeLength': 'Length of the crossfades between two delays (renderType 3 and 4)',
            'xFadeFunction': 'Curve of the crossfades: 0 cosine, 1 cosine squared, 2 linear, 3 tanh, 4 square root, 5 '
                             'logarithmic, 6 sigmoid',
            'xFadeThreshold': 'Change of a delay in samples (1 or more) from which a crossfade is made',
            'reportAll': 'Write all settings to the console',
            'warnings': 'When on (1), wrong messages are reported in the console',
            'airfilter': 'Cutoff frequency in Hz of the filter for the loss of high frequencies in air',
            'getDirTable': 'Read the directivity of the source from the table object with this name',
            'highCf': 'Frequency of the high shelf filter of a wall: wall (1 to 6), Hz',
            'lowCf': 'Frequency of the low shelf filter of a wall: wall (1 to 6), Hz',
            'lowAbsorption': 'Gain of the low frequencies at a wall: wall (1 to 6), gain',
            'midAbsorption': 'Gain of the middle frequencies at a wall: wall (1 to 6), gain',
            'highAbsorption': 'Gain of the high frequencies at a wall: wall (1 to 6), gain',
            'wallFilter': 'All settings of a wall at once: wall (1 left, 2 right, 3 front, 4 rear, 5 floor, 6 ceiling), '
                          'low, middle and high gain, low and high frequency in Hz'}},
    'jcom.wavetable≈': {'attributes': {
        'waveform': 'Waveform: sine, cosine, sawtooth, square, triangle or ramp',
        'interpolation': 'How values between two table entries are found: none, linear, or lfo (one value per signal '
                         'vector: cheapest, for slow control signals)',
        'frequency': 'Frequency in Hz', 'gain': 'Gain in decibels', 'numChannels': COMMON_ATTRIBUTES['numChannels']}},
    'jcom.zerox~': {
        'desc': 'Counts how often a signal crosses zero in each group of samples: high for noise and bright sounds, low for '
                'low notes.',
        'attributes': {'size': 'Number of samples in a group; the first outlet gives the crossings divided by it'}},
    'jcom.xfade~': {
        'messages': {'float': 'Set the position (see the attribute position)'},
        'attributes': {'position': '0 = only the first input, 1 = only the second; a signal at the last inlet overrides '
                                   'it'}},
}
