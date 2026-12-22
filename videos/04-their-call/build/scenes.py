"""Build the square HyperFrames composition. All artwork is drawn in film coordinates."""
from pathlib import Path
import random
import re
from string import Template

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'build'

# Both characters face right in local coordinates. Mirror the friend in the café two-shot.
# Keep the jaw, eyes, forearm and hoodie separate for acting, blinks and breathing.
def head(friend):
    skin, shade, light = ('#d5844c', '#8b4933', '#ffc783') if friend else ('#ffbd76', '#cc6440', '#ffe0a0')
    hair = """
      <path fill="#17171b" d="M88 184 Q48 165 56 132 Q20 101 55 72 Q44 39 84 36 Q92 -3 134 9 Q160 -19 193 5 Q228 -11 246 14 Q285 0 298 35 Q345 37 336 78 Q363 117 319 131 L298 114 Q266 126 257 99 Q233 122 205 107 Q208 139 183 141 L175 184 Z"/>
      <path fill="#383440" stroke="none" d="M64 100 Q51 74 86 68 Q75 44 106 45 Q107 20 136 27 Q152 3 186 25 Q213 8 237 36 Q199 25 190 55 Q160 26 135 68 Q91 54 91 101Z"/>
      <path stroke="#ffb95a" fill="none" stroke-width="6" d="M197 6 Q228 -10 245 14 Q285 1 299 36 Q339 35 336 77 Q352 100 331 119"/>
      <path stroke="#64534e" fill="none" stroke-width="4" d="M92 131 Q64 106 95 88 M130 76 Q147 50 173 68 M197 63 Q224 42 237 68 M120 30 Q128 16 149 24"/>
    """ if friend else """
      <path fill="#17171b" d="M98 204 Q38 151 56 72 L36 76 Q55 43 92 38 L74 26 Q137 0 204 14 L196 -2 Q243 16 293 7 Q360 -6 333 60 Q325 87 292 89 Q260 69 209 102 L190 163 L173 171 L157 140 Z"/>
      <path fill="#3d3b43" stroke="none" d="M81 112 Q77 56 167 50 L136 37 Q226 56 318 25 Q308 50 267 53 Q214 54 166 79 L172 61 Q101 71 81 112"/>
      <path stroke="#ffa329" fill="none" stroke-width="6" d="M209 4 Q247 17 292 7 Q358 -6 334 59 Q325 84 300 87"/>
      <path stroke="#624942" stroke-width="4" fill="none" d="M101 119 L126 89 M106 137 L139 95 M116 150 L140 122"/>
    """
    detail = """
      <path fill="none" stroke-width="5" d="M309 221 Q286 223 274 210"/>
      <path d="M229 205 l-6 8 m20 -10 l-6 8 m20 -10 l-5 8" stroke="#994438" stroke-width="4"/>
    """ if friend else """
      <path fill="#222128" d="M173 174 L196 150 Q202 212 242 211 Q272 190 311 202 L313 217 Q283 211 272 221 Q296 234 312 227 Q316 280 269 284 Q176 267 173 174Z"/>
      <path fill="none" stroke="#46414b" stroke-width="4" d="M202 203 l14 28 m0 -16 l10 24 m5 -12 l7 14 m44 8 l9 -7"/>
      <g fill="#222128" stroke-width="8">
        <path d="M252 137 Q252 177 278 180 Q311 185 306 135 Z" fill="#ffdd9c" fill-opacity=".24"/>
        <path d="M253 141 L170 143 M309 139 l10 -3"/>
        <path stroke="#fff1ca" stroke-width="4" d="M266 144 l-7 11 M277 144 l-12 19"/>
      </g>
    """
    return f"""
    <g class="head" id="portrait-{int(friend)}" stroke="#16151b" stroke-linejoin="round" stroke-linecap="round" stroke-width="7">
      <path fill="{skin}" d="M115 173 Q62 53 197 42 Q304 36 301 133 L302 150 L330 182 Q331 190 308 192 L309 212 Q332 261 281 266 L230 261 L210 302 L95 263 Z"/>
      <path fill="{shade}" stroke="none" d="M120 156 L194 133 L212 126 L202 181 L241 240 L279 262 L224 256 L201 295 L98 268Z"/>
      <path fill="{light}" stroke="none" d="M277 86 L296 114 L298 151 L325 182 L306 182 L288 162 Z M300 175 Q254 184 246 199 L275 198Z"/>
      {hair}
      <path fill="{skin}" d="M176 155 C148 106 112 148 142 183 Q158 203 176 186" />
      <path stroke="{shade}" fill="none" stroke-width="6" d="M146 154 Q156 145 165 168 L155 168"/>
      <path class="brow" d="M252 125 Q270 111 288 120" stroke-width="10" fill="none"/>
      <g class="eye">
        <path d="M266 149 Q277 142 287 148 Q282 160 266 149" fill="#fff9dd" stroke-width="3"/>
        <ellipse fill="#111216" stroke="none" cx="282" cy="149" rx="5.6" ry="9"/>
      </g>
      <path fill="none" stroke-width="4" d="M300 191 l-7 -3"/>
      {detail}
    </g>"""


def person(friend):
    color, mid, dark = ('#ffedc8','#d6a975','#906049') if friend else ('#ff971d','#e05b17','#a13c1b')
    collar = """
      <path fill="#211e25" d="M98 218 Q136 282 215 271 L230 299 Q119 321 78 241Z"/>
      <path d="M70 249 Q115 320 225 305 M223 275 L257 383" fill="none" stroke-width="4"/>
      <path d="M267 326 l22 64 h-57 l-17 -43" stroke-width="4" fill="#e0ad78"/>
    """ if friend else """
      <path fill="#ffaf30" d="M224 295 Q200 262 124 236 Q48 192 16 248 Q-10 293 62 328 L35 282 Q108 275 224 295Z"/>
      <path d="M70 258 Q135 257 224 301 L189 266 M213 303 Q207 348 234 422 M242 319 L263 391" fill="none" stroke-width="5"/>
      <path d="M235 407 l5 19 M260 377 l6 15" stroke="#fff2cc" stroke-width="8"/>
    """
    return f"""
    <g class="{'friend' if friend else 'you'}" stroke="#16151b" stroke-linecap="round" stroke-linejoin="round" stroke-width="8">
      <path fill="{color}" d="M-26 549 Q-6 323 88 242 L174 237 Q305 260 332 418 L370 560Z"/>
      <path fill="{mid}" stroke="none" d="M-10 535 L28 338 L94 303 L162 321 L219 491 L267 399 L295 490 L326 529Z"/>
      <path fill="{dark}" stroke="none" d="M122 520 L164 355 L181 414 L195 381 L218 480 L254 477 L325 414 L335 529Z"/>
      <path fill="#ffce7e" stroke="none" d="M245 282 Q304 303 327 419 L315 430 L287 337Z"/>
      {head(friend)}
      {collar}
      <g class="arm">
        <path fill="#ac5031" d="M314 433 L340 361 Q341 333 362 326 L378 351 L415 390 L389 435 L348 465Z"/>
        <g transform="rotate(19 381 352)">
          <rect x="352" y="282" width="79" height="142" rx="16" fill="#a58771"/>
          <rect x="345" y="282" width="78" height="142" rx="15" fill="#292936"/>
          <rect x="356" y="293" width="24" height="42" rx="11" fill="#181821" stroke-width="3"/>
          <circle cx="368" cy="305" r="6" fill="#73717a" stroke="none"/>
          <circle cx="368" cy="322" r="6" fill="#60565a" stroke="none"/>
          <path d="M428 306 v62" stroke-width="3" stroke="#ffe1a1"/>
        </g>
        <path fill="{'#d5844c' if friend else '#ffbd76'}" d="M310 432 Q304 415 323 391 L350 358 Q376 339 398 346 Q414 354 397 367 Q428 356 422 381 Q435 392 416 405 Q420 420 401 430 L343 462Z"/>
        <path fill="none" stroke-width="5" d="M397 367 L370 377 M422 381 L382 394 M416 405 L388 413"/>
        <path fill="{color}" d="M59 324 Q16 365 46 478 Q70 563 187 549 L360 453 L316 397 L193 453 L152 360"/>
        <path stroke="none" fill="{mid}" d="M55 383 L84 477 L117 490 L103 451 L155 505 L304 443 L322 469 L185 545 Q60 562 55 423Z"/>
        <path fill="{mid}" d="M278 413 L315 392 L365 456 L322 481Z"/>
        <path stroke-width="4" fill="none" d="M287 411 l43 60 M298 406 l43 59 M309 402 l44 58 M176 484 l19 -30 l-43 12 M76 338 Q123 316 151 363"/>
        <path fill="url(#hatch)" stroke="none" d="M52 438 L104 512 L178 539 Q68 562 52 438Z"/>
      </g>
    </g>"""


def cafe():
    rng = random.Random(8)
    skyline = []
    for x in range(-30, 1100, 72):
        y = rng.randrange(582, 793)
        skyline.append(f'<path d="M{x} 880 V{y} h76 V880" fill="#542f2c"/>')
        for row in range(y+16, 838, 31):
            for col in (x+14,x+43):
                if rng.random() < .48:
                    skyline.append(f'<rect x="{col}" y="{row}" width="14" height="18" fill="#f89838" opacity=".72"/>')
    return f"""
    <g class="window">
      <circle cx="540" cy="772" r="414" fill="url(#sun)"/>
      <circle cx="540" cy="772" r="414" fill="url(#dots)" opacity=".32"/>
      <path fill="#fff1b3" opacity=".64" d="M255 544 L523 539 L336 531Z M539 565 L844 552 L832 558Z M450 627 L649 611 L688 620Z"/>
      <g clip-path="url(#horizon)">{''.join(skyline)}
        <path d="M36 909 V800 H431 V765 H480 V835 H660 V791 H760 V728 H1050 V943Z" fill="#261f25"/>
      </g>
    </g>
    <g class="couple">
      <g transform="translate(-28,432)">{person(False)}</g>
      <g transform="translate(1108,432) scale(-1,1)">{person(True)}</g>
      <path d="M0 967 H1080 V1080 H0Z" fill="#1e1a21"/>
      <path fill="#d58947" d="M0 966 H1080 V980 L6 974Z M565 1023 l310 -7 l-189 7Z M18 1016 l311 -5 l-60 7Z"/>
      <g class="coffee" stroke="#15141a" stroke-width="7" stroke-linejoin="round">
        <path fill="none" stroke="#eda358" stroke-width="14" d="M627 886 Q684 874 664 914 Q661 928 628 931"/>
        <path fill="#fff1d2" d="M530 874 L540 958 Q545 976 584 976 Q625 974 626 958 L638 874Z"/>
        <path fill="#dc975d" stroke="none" d="M535 878 L545 954 Q554 973 592 970 L562 941 L554 880Z"/>
        <ellipse cx="584" cy="875" rx="54" ry="10" fill="#382327" stroke="#ffda93" stroke-width="5"/>
        <path class="steam" d="M573 845 C553 813 602 809 575 782 M600 844 Q591 834 605 809" stroke="#ffe7b4" opacity=".7" stroke-width="5" fill="none"/>
      </g>
    </g>"""


# Spine titles echo the first film. The books gradually obscure the listener.
def books():
    titles = ['MONETARY HISTORY', 'YAP ISLAND STONE MONEY', 'BRETTON WOODS',
              'WTF HAPPENED IN 1971?', 'THE FALL OF EMPIRES',
              'AUSTRIAN ECONOMICS', '100 HOURS OF STUDY']
    colors = ['#cc6234', '#f8d497', '#346566', '#e78025', '#944239', '#374453', '#ffae21']
    out = []
    for i, (title,color) in enumerate(zip(titles,colors)):
        w = (605, 553, 618, 572, 583, 550, 616)[i]
        x = 708-w/2 + (10, 21, 1, -8, 2, 20, -6)[i]
        ink = '#201c21' if i in (1,3,6) else '#fff0d0'
        y = 898-i*79
        out.append(f"""
          <g transform="translate({x} {y})">
           <g class="book">
            <rect width="{w}" height="80" rx="13" fill="{color}" stroke="#17161a" stroke-width="8"/>
            <path stroke="{ink}" opacity=".68" fill="none" stroke-width="4" d="M26 6V75 M36 6V75 M{w-36} 6V75 M{w-26} 6V75 M8 14H{w-8}"/>
            <text x="{w/2}" y="56" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="39" fill="{ink}">{title}</text>
            <path fill="#221015" opacity=".26" d="M4 67H{w-5}V75H4Z"/>
           </g>
          </g>""")
    return ''.join(out)


def avatar(friend):
    return f"""<svg viewBox="0 0 360 360" class="avatar">
      <circle cx="180" cy="180" r="180" fill="{'#ffbf60' if friend else '#f57e25'}"/>
      <g transform="{'translate(382 40) scale(-1 1)' if friend else 'translate(-15 40)'}">
        <path fill="{'#ffebbb' if friend else '#ff941c'}" d="M0 330 Q42 204 152 230 Q275 251 300 340Z" stroke="#18171b" stroke-width="8"/>
        <use href="#portrait-{int(friend)}"/>
      </g>
    </svg>"""


def graphic(markup):
    """Keep generated SVG grouped by layer, with one line per group of paths."""
    return re.sub(r'>\s+<(?!/?g[ >])', '><', markup)


def build():
    # Explicit inserts keep text in the HTML readable and the JS timeline editable.
    html = (SRC / "film.html").read_text()
    result = Template(html).substitute(cafe=graphic(cafe()), books=graphic(books()), friend=graphic(avatar(True)),
                                       you=graphic(avatar(False)))
    (ROOT / "index.html").write_text(result)
    print("Built index.html")


if __name__ == '__main__':
    build()
