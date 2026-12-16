from unittest.mock import AsyncMock, MagicMock, PropertyMock, patch
import discord
import pytest
import soundBot


@pytest.fixture(autouse=True)
def reset_state():
    soundBot.not_connected_message_sent = False
    soundBot.voice_ready = False
    with patch.object(type(soundBot.bot), "user", new_callable=PropertyMock) as mock_user:
        mock_user.return_value = MagicMock(name="SoundBotUser")
        yield


@pytest.mark.asyncio
async def test_wb01_on_ready_loop_zero_retries_success():
    voice_channel = MagicMock(spec=discord.VoiceChannel)
    voice_channel.name = "Gaming"
    voice_channel.connect = AsyncMock()

    with (
        patch.object(soundBot.bot, "fetch_channel", new=AsyncMock(return_value=voice_channel)),
        patch.object(type(soundBot.bot), "voice_clients", new_callable=PropertyMock, return_value=[]),
    ):
        await soundBot.on_ready()

    voice_channel.connect.assert_awaited_once()
    assert soundBot.voice_ready is True


@pytest.mark.asyncio
async def test_wb02_on_ready_loop_multiple_retries_exponential_backoff():
    voice_channel = MagicMock(spec=discord.VoiceChannel)
    voice_channel.name = "Gaming"
    voice_channel.connect = AsyncMock(
        side_effect=[
            discord.ClientException("Temporary gateway timeout"),
            OSError("Socket reset"),
            None,
        ]
    )
    mock_sleep = AsyncMock()

    with (
        patch.object(soundBot.bot, "fetch_channel", new=AsyncMock(return_value=voice_channel)),
        patch.object(type(soundBot.bot), "voice_clients", new_callable=PropertyMock, return_value=[]),
        patch("asyncio.sleep", new=mock_sleep),
    ):
        await soundBot.on_ready()

    assert voice_channel.connect.await_count == 3
    assert [call.args[0] for call in mock_sleep.await_args_list] == [1, 2]
    assert soundBot.voice_ready is True


@pytest.mark.asyncio
async def test_wb03_on_ready_skips_connect_when_already_connected():
    voice_channel = MagicMock(spec=discord.VoiceChannel)
    voice_channel.connect = AsyncMock()
    existing_vc = MagicMock()

    with (
        patch.object(soundBot.bot, "fetch_channel", new=AsyncMock(return_value=voice_channel)),
        patch.object(type(soundBot.bot), "voice_clients", new_callable=PropertyMock, return_value=[existing_vc]),
    ):
        await soundBot.on_ready()

    voice_channel.connect.assert_not_awaited()
    assert soundBot.voice_ready is True


@pytest.mark.asyncio
async def test_wb04_on_ready_fetch_channel_failure_and_non_voice_channel():
    with patch.object(
        soundBot.bot, "fetch_channel", new=AsyncMock(side_effect=discord.NotFound(MagicMock(), "Missing"))
    ):
        await soundBot.on_ready()
    assert soundBot.voice_ready is False

    text_channel = MagicMock(spec=discord.TextChannel)
    with patch.object(soundBot.bot, "fetch_channel", new=AsyncMock(return_value=text_channel)):
        await soundBot.on_ready()
    assert soundBot.voice_ready is False


@pytest.mark.asyncio
async def test_wb05_on_message_not_connected_flag_suppresses_duplicate_alerts():
    channel = MagicMock(name="Gaming")
    msg1 = MagicMock(content="yes")
    msg1.author = MagicMock()
    msg1.author.voice = MagicMock(channel=channel)
    msg1.channel = MagicMock(send=AsyncMock())

    msg2 = MagicMock(content="no")
    msg2.author = MagicMock()
    msg2.author.voice = MagicMock(channel=channel)
    msg2.channel = MagicMock(send=AsyncMock())

    soundBot.voice_ready = False
    await soundBot.on_message(msg1)
    await soundBot.on_message(msg2)

    msg1.channel.send.assert_awaited_once_with("I'm still connecting to the voice channel. Please wait.")
    msg2.channel.send.assert_not_awaited()
    assert soundBot.not_connected_message_sent is True


@pytest.mark.asyncio
async def test_wb06_on_message_ffmpeg_error_caught_and_notifies_user():
    channel = MagicMock(name="Gaming")
    voice_client = MagicMock(channel=channel)
    voice_client.is_playing.return_value = False

    msg = MagicMock(content="yes")
    msg.author = MagicMock()
    msg.author.voice = MagiccMock(channel=channel)
    msg.channel = MagicMock(send=AsyncMock())

    soundBot.voice_ready = True

    with (
        patch.object(type(soundBot.bot), "voice_clients", new_callable=PropertyMock, return_value=[voice_client]),
        patch("discord.FFrmpegPCMAudio", side_effect=OSError("ffmpeg executable not found")),
    ):
        await soundBot.on_message(msg)

    voice_client.play.assert_not_called()
    msg.channel.send.assert_awaited_once_with("Error playing that sound file.")
