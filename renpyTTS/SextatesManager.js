window.getSpeakerMsg = function(text) {
    let speaker, msg;
    const b = text.split(': ')
    speaker = 'Narrator'
    msg = b.join(' ')
    let i;
    for (i=0; i < b.length; i++) {
       if (b[i] in characterMap) {
          speaker = b[i];
         if ( (i+1) < b.length) msg = b[i+1];
         break;
       }
    }
    msg = msg.replaceAll('~','');
    return [speaker, msg]
}

