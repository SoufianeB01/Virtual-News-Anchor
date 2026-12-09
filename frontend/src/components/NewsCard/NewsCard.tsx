import { Link } from 'react-router-dom';
import type { NewsArticle } from '../../types/news';
import { formatDate } from '../../utils/formatDate';
import './NewsCard.css';

export default function NewsCard({ article }: {
    article: NewsArticle;
}) {
    const words = (article.samenvatting || "").trim().split(/\s+/);
    const preview = words.slice(0, 10).join(" ") +
        (words.length > 10 ? "…" : "");

    const date = formatDate(article.datum);

    return <Link
        className="news-card"
        to={'/artikel?link=' + encodeURIComponent(article.link)}
        state={article}
    >
        {article.afbeelding && <img src={article.afbeelding} alt="" />}

        <h2>{article.titel}</h2>

        <p>{preview}</p>

        <small>
            {date && <>
                <time dateTime={article.datum || undefined}>
                    {date}
                </time>
                <br />
            </>}
            Bron: NOS
        </small>
    </Link>;
}
