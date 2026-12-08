cmake_minimum_required(VERSION 3.21) 

project(CypherSafe VERSION 2.0.0 LANGUAGES CXX RC)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 REQUIRED COMPONENTS Widgets Sql Network)
find_package(OpenSSL REQUIRED)
find_package(SQLite3 REQUIRED)

find_library(ARGON2_LIBRARY NAMES argon2 REQUIRED)
find_path(ARGON2_INCLUDE_DIR NAMES argon2.h REQUIRED)

qt_add_executable(CypherSafe
    src/main.cpp
    src/auth.cpp
    src/security.cpp
    src/database.cpp
    src/vault.cpp
    src/categories.cpp
    src/favicon.cpp
    include/favicon.h
    app.rc
)

qt_add_resources(CypherSafe "application_icons"
    PREFIX "/icons"
    BASE "${CMAKE_CURRENT_SOURCE_DIR}/../assets"
    FILES
        "${CMAKE_CURRENT_SOURCE_DIR}/../assets/cyphersafe.ico"
)

target_include_directories(CypherSafe PRIVATE
    include
    ${ARGON2_INCLUDE_DIR}
)

target_link_libraries(CypherSafe PRIVATE
    Qt6::Widgets
    Qt6::Sql
    Qt6::Network
    OpenSSL::Crypto
    SQLite::SQLite3
    ${ARGON2_LIBRARY}
)

set_target_properties(CypherSafe PROPERTIES
    WIN32_EXECUTABLE TRUE
)
