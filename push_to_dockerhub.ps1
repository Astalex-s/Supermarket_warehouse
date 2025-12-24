# Скрипт для загрузки образа в Docker Hub
# Использование: .\push_to_dockerhub.ps1

$Username = "alxastech"
$ImageName = "supermarket-app"
$Tag = "latest"
$FullImageName = "${Username}/${ImageName}:${Tag}"

Write-Host "=== Загрузка образа в Docker Hub ===" -ForegroundColor Cyan
Write-Host "Username: $Username" -ForegroundColor Yellow
Write-Host "Image: $FullImageName" -ForegroundColor Yellow
Write-Host ""

# Проверка существования образа
Write-Host "Проверка образа..." -ForegroundColor Yellow
$imageExists = docker images "$FullImageName" -q
if (-not $imageExists) {
    Write-Host "Образ не найден. Собираю образ..." -ForegroundColor Yellow
    docker build -t $FullImageName .
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Ошибка при сборке образа!" -ForegroundColor Red
        exit 1
    }
    Write-Host "✓ Образ собран" -ForegroundColor Green
} else {
    Write-Host "✓ Образ найден: $FullImageName" -ForegroundColor Green
}

Write-Host ""

# Вход в Docker Hub
Write-Host "Вход в Docker Hub..." -ForegroundColor Yellow
Write-Host "Введите ваш password для Docker Hub (username: $Username):" -ForegroundColor Cyan
docker login -u $Username

if ($LASTEXITCODE -ne 0) {
    Write-Host "Ошибка при входе в Docker Hub!" -ForegroundColor Red
    Write-Host "Убедитесь, что:" -ForegroundColor Yellow
    Write-Host "  1. Вы ввели правильный пароль" -ForegroundColor Yellow
    Write-Host "  2. У вас есть доступ к аккаунту $Username" -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ Успешный вход в Docker Hub" -ForegroundColor Green
Write-Host ""

# Загрузка образа
Write-Host "Загрузка образа в Docker Hub..." -ForegroundColor Yellow
Write-Host "Это может занять некоторое время в зависимости от размера образа..." -ForegroundColor Cyan
docker push $FullImageName

if ($LASTEXITCODE -ne 0) {
    Write-Host "Ошибка при загрузке образа!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== Успешно! ===" -ForegroundColor Green
Write-Host "Образ загружен: $FullImageName" -ForegroundColor Green
Write-Host "Доступен по адресу: https://hub.docker.com/r/$Username/$ImageName" -ForegroundColor Cyan
Write-Host ""
Write-Host "Для использования образа выполните:" -ForegroundColor Yellow
Write-Host "  docker pull $FullImageName" -ForegroundColor White
Write-Host "  docker run -d -p 5000:5000 $FullImageName" -ForegroundColor White

