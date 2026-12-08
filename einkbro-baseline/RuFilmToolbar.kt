package info.plateaukao.einkbro.view.compose

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.Button
import androidx.compose.material.ButtonDefaults
import androidx.compose.material.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun RuFilmToolbar(title: String, navigate: (String) -> Unit, search: () -> Unit, back: () -> Unit, refresh: () -> Unit, menu: () -> Unit) {
    val base = "https://rufilmtv.tv"
    val sections = listOf("Главная" to "/", "Фильмы" to "/films", "Сериалы" to "/serials", "Мультфильмы" to "/cartoon", "ТВ-шоу" to "/tv-show", "Трейлеры" to "/trailers")
    Column(Modifier.fillMaxWidth().background(Color(0xFF171719)).padding(horizontal = 12.dp, vertical = 5.dp)) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Text("RuFilm", color = Color.White, fontSize = 22.sp, fontWeight = FontWeight.Bold)
            Text(" TV", color = Color(0xFFE53950), fontSize = 22.sp, fontWeight = FontWeight.Bold)
            Spacer(Modifier.width(14.dp))
            Text(title, color = Color(0xFFB7B7BD), fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
            RuFilmNavButton("Поиск", search)
            RuFilmNavButton("Меню", menu)
        }
        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
            sections.forEach { (label, route) ->
                RuFilmNavButton(label) { navigate(base + route) }
            }
            RuFilmNavButton("Назад", back)
            RuFilmNavButton("Обновить", refresh)
        }
    }
}

@Composable
private fun RuFilmNavButton(label: String, action: () -> Unit) {
    var focused by remember { mutableStateOf(false) }
    val shape = RoundedCornerShape(8.dp)
    Button(onClick = action,
        modifier = Modifier.heightIn(min = 42.dp).onFocusChanged { focused = it.isFocused }
            .border(if (focused) 2.dp else 0.dp, if (focused) Color.White else Color.Transparent, shape),
        shape = shape,
        colors = ButtonDefaults.buttonColors(backgroundColor = if (focused) Color(0xFFD9293E) else Color(0xFF29292C), contentColor = Color.White),
        contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp),
        elevation = ButtonDefaults.elevation(defaultElevation = 0.dp, pressedElevation = 0.dp)
    ) { Text(label, fontSize = 13.sp, maxLines = 1) }
}
