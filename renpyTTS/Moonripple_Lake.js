window.getSpeakerMsg = function(text) {
    let speaker, msg;
    const b = text.split(': ')
    speaker = 'Narrator'
    msg = b.join(' ')
    if (b.length >= 2) {
       speaker = b[b.length - 2];
       msg = b[b.length - 1];
    }
    speaker = speaker.replaceAll(' ','_')
    msg = msg.replaceAll('~','');
    return [speaker, msg]
}

