init -1 python:
    import socket

    sock = socket.socket()
    sock.connect(("127.0.0.1", 5000))
    def custom_neural_tts_speak(what):

     clean_text = str(renpy.substitute(what))
     if not clean_text:
        return

     try:
        sock.sendall((clean_text.replace('\n','~')).encode())
     except:
        pass

init python:
    config.tts_function = custom_neural_tts_speak
init 999 python:
    if 'self_voicing' in config.keymap:
        if 'K_v' not in config.keymap['self_voicing']:
            config.keymap['self_voicing'].append('K_v')
            
        if 'v' not in config.keymap['self_voicing']:
            config.keymap['self_voicing'].append('v')
